from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
from django.http import JsonResponse
from .models import AttendanceRecord, LeaveRequest
from .forms import LeaveRequestForm, LeaveReviewForm
from apps.accounts.models import User
from apps.accounts.decorators import tl_required
import datetime

# ── Attendance time thresholds ─────────────────────────────────────────────────
OFFICE_START   = datetime.time(9,  30)   # On-time: before 09:30
LATE_THRESHOLD = datetime.time(10,  0)   # Late:    09:30 – 10:00
ABSENT_CUTOFF  = datetime.time(10, 30)   # Absent:  after 10:30 (no check-in)



def get_late_threshold():
    time_str = getattr(settings, 'LATE_THRESHOLD_TIME', '10:00')
    h, m = time_str.split(':')
    return datetime.time(int(h), int(m))


def get_office_start():
    time_str = getattr(settings, 'OFFICE_START_TIME', '09:30')
    h, m = time_str.split(':')
    return datetime.time(int(h), int(m))


@login_required
def mark_attendance_view(request):
    today = timezone.localdate()
    record, created = AttendanceRecord.objects.get_or_create(
        employee=request.user, date=today,
        defaults={'status': 'absent'}
    )

    if request.method == 'POST':
        action = request.POST.get('action')
        now_time = timezone.localtime().time()

        if action == 'check_in' and not record.check_in_time:
            record.check_in_time = now_time
            late_threshold = get_late_threshold()
            absent_threshold = datetime.time(10, 30)
            
            if now_time > absent_threshold:
                record.status = 'absent'
                messages.error(request, f'Checked in at {now_time.strftime("%I:%M %p")}. You are marked as Absent (arrived after 10:30 AM).')
                from apps.notifications.services import notify_late_arrival
                notify_late_arrival(request.user, now_time)
            elif now_time > late_threshold:
                record.status = 'late'
                messages.warning(request, f'Checked in at {now_time.strftime("%I:%M %p")}. You are marked as Late.')
                # Notify TL
                from apps.notifications.services import notify_late_arrival
                notify_late_arrival(request.user, now_time)
            else:
                record.status = 'present'
                messages.success(request, f'Checked in successfully at {now_time.strftime("%I:%M %p")}!')
            record.save()

        elif action == 'check_out' and record.check_in_time and not record.check_out_time:
            record.check_out_time = now_time
            record.save()
            messages.success(request, f'Checked out at {now_time.strftime("%I:%M %p")}. Have a good day!')

        return redirect('attendance:mark')

    return render(request, 'attendance/mark_attendance.html', {
        'record': record,
        'today': today,
        'now': timezone.localtime(),
        'office_start': get_office_start(),
        'late_time': get_late_threshold(),
    })


@login_required
def leave_request_view(request):
    today = timezone.localdate()
    my_leaves = LeaveRequest.objects.filter(employee=request.user).order_by('-submitted_at')[:10]

    if request.method == 'POST':
        form = LeaveRequestForm(request.POST)
        if form.is_valid():
            leave = form.save(commit=False)
            leave.employee = request.user
            leave.save()
            # Notify TL
            from apps.notifications.services import notify_leave_request
            notify_leave_request(leave)
            messages.success(request, 'Leave request submitted successfully! Waiting for TL approval.')
            return redirect('attendance:leave_request')
    else:
        form = LeaveRequestForm(initial={'date': today})

    return render(request, 'attendance/leave_request.html', {
        'form': form, 'my_leaves': my_leaves
    })


@tl_required
def leave_approval_view(request):
    pending_leaves = LeaveRequest.objects.filter(status='pending').order_by('-submitted_at')
    if request.user.is_team_leader:
        # TL sees only their team members
        team_ids = request.user.team_members.values_list('id', flat=True)
        pending_leaves = pending_leaves.filter(employee_id__in=team_ids)

    return render(request, 'attendance/leave_approval.html', {
        'pending_leaves': pending_leaves
    })


@tl_required
def review_leave_view(request, pk):
    leave = get_object_or_404(LeaveRequest, pk=pk)
    if request.method == 'POST':
        form = LeaveReviewForm(request.POST, instance=leave)
        if form.is_valid():
            leave = form.save(commit=False)
            leave.reviewed_by = request.user
            leave.reviewed_at = timezone.now()
            leave.save()
            # Update attendance record if approved
            if leave.status == 'approved':
                att_status = 'wfh' if leave.leave_type == 'wfh' else 'leave'
                AttendanceRecord.objects.update_or_create(
                    employee=leave.employee, date=leave.date,
                    defaults={'status': att_status, 'marked_by': request.user}
                )
            from apps.notifications.services import notify_leave_reviewed
            notify_leave_reviewed(leave)
            messages.success(request, f'Leave request {leave.get_status_display()} successfully!')
            return redirect('attendance:leave_approval')
    else:
        form = LeaveReviewForm(instance=leave)
    return render(request, 'attendance/leave_review.html', {'form': form, 'leave': leave})


@login_required
def attendance_list_view(request):
    from apps.accounts.models import User
    date_str = request.GET.get('date', str(timezone.localdate()))
    employee_id = request.GET.get('employee', '')
    try:
        filter_date = datetime.date.fromisoformat(date_str)
    except (ValueError, TypeError):
        filter_date = timezone.localdate()

    if request.user.is_owner:
        records = AttendanceRecord.objects.filter(date=filter_date).select_related('employee')
        employees = User.objects.filter(is_active=True).exclude(role='owner')
    elif request.user.is_team_leader:
        team_ids = request.user.team_members.values_list('id', flat=True)
        records = AttendanceRecord.objects.filter(date=filter_date, employee_id__in=team_ids).select_related('employee')
        employees = User.objects.filter(id__in=team_ids, is_active=True)
    else:
        records = AttendanceRecord.objects.filter(date=filter_date, employee=request.user)
        employees = User.objects.filter(id=request.user.id)

    if employee_id:
        records = records.filter(employee_id=employee_id)

    return render(request, 'attendance/attendance_list.html', {
        'records': records,
        'filter_date': filter_date,
        'employees': employees,
        'employee_filter': employee_id,
    })


@login_required
def attendance_delete_view(request, pk):
    record = get_object_or_404(AttendanceRecord, pk=pk)
    # Check permissions
    is_authorized = request.user.is_owner or (
        request.user.is_team_leader and record.employee.team_leader == request.user
    )
    if not is_authorized:
        messages.error(request, "You do not have permission to delete this attendance record.")
        return redirect('attendance:list')

    if request.method == 'POST':
        emp_name = record.employee.full_name
        record_date = record.date.strftime('%B %d, %Y')
        record.delete()
        messages.success(request, f'Attendance record for "{emp_name}" on {record_date} deleted successfully.')
        return redirect('attendance:list')

    return render(request, 'attendance/attendance_confirm_delete.html', {'record': record})


@login_required
def leave_delete_view(request, pk):
    leave = get_object_or_404(LeaveRequest, pk=pk)
    # Check permissions: Owner, TL of employee, or Employee themselves (if pending)
    is_employee_owner = (leave.employee == request.user and leave.status == 'pending')
    is_authorized = request.user.is_owner or is_employee_owner or (
        request.user.is_team_leader and leave.employee.team_leader == request.user
    )
    if not is_authorized:
        messages.error(request, "You do not have permission to delete/cancel this leave request.")
        if request.user.is_team_leader or request.user.is_owner:
            return redirect('attendance:leave_approval')
        return redirect('attendance:leave_request')

    if request.method == 'POST':
        emp_name = leave.employee.full_name
        leave_date = leave.date.strftime('%B %d, %Y')
        leave.delete()
        messages.success(request, f'Leave request for "{emp_name}" on {leave_date} deleted/cancelled successfully.')
        if request.user.is_team_leader or request.user.is_owner:
            return redirect('attendance:leave_approval')
        return redirect('attendance:leave_request')

    return render(request, 'attendance/leave_confirm_delete.html', {'leave': leave})


@login_required
def qr_scan_view(request):
    if request.method == 'POST':
        # Simulate marking attendance from QR token
        today = timezone.localdate()
        record, created = AttendanceRecord.objects.get_or_create(
            employee=request.user, date=today,
            defaults={'status': 'present'}
        )
        if created:
            record.check_in_time = timezone.localtime().time()
            record.status = 'present'
            record.save()
            messages.success(request, 'QR Attendance Marked Successfully!')
        else:
            messages.info(request, 'Attendance already marked for today.')
        return JsonResponse({'status': 'success'})
    return render(request, 'attendance/qr_scan.html')


@login_required
def face_scan_view(request):
    if request.method == 'POST':
        # Simulate marking attendance from Face ID
        today = timezone.localdate()
        record, created = AttendanceRecord.objects.get_or_create(
            employee=request.user, date=today,
            defaults={'status': 'present'}
        )
        if created:
            record.check_in_time = timezone.localtime().time()
            record.status = 'present'
            record.save()
            messages.success(request, 'Face ID Verified! Attendance Marked.')
        else:
            messages.info(request, 'Attendance already marked for today.')
        return JsonResponse({'status': 'success'})
    return render(request, 'attendance/face_scan.html')


@login_required
def run_auto_absent_view(request):
    """
    Owner-only manual trigger to run the auto-absent job immediately.
    Useful if the scheduler missed a run or for testing.
    GET  → shows confirmation page
    POST → runs the job and redirects to attendance list
    """
    if not request.user.is_owner:
        messages.error(request, 'Only owners can trigger the auto-absent job.')
        return redirect('attendance:list')

    if request.method == 'POST':
        today = timezone.localdate()
        now_time = timezone.localtime().time()

        employees = User.objects.filter(is_active=True).exclude(role='owner')

        existing_ids = set(
            AttendanceRecord.objects.filter(date=today)
            .values_list('employee_id', flat=True)
        )

        # Employees on approved leave today
        on_leave_ids = set(
            LeaveRequest.objects.filter(
                date=today, end_date__isnull=True, status='approved'
            ).values_list('employee_id', flat=True)
        )
        on_leave_ids |= set(
            LeaveRequest.objects.filter(
                date__lte=today, end_date__gte=today, status='approved'
            ).values_list('employee_id', flat=True)
        )

        count = 0
        for emp in employees:
            if emp.id in on_leave_ids:
                continue
            if emp.id in existing_ids:
                continue
            AttendanceRecord.objects.create(
                employee=emp,
                date=today,
                status='absent',
                notes=f'Manually auto-marked absent by {request.user.full_name} at {now_time.strftime("%I:%M %p")}.',
            )
            count += 1

        if count:
            messages.warning(
                request,
                f'✓ Auto-absent job completed: {count} employee(s) marked absent for {today}.'
            )
        else:
            messages.success(
                request,
                f'✓ Auto-absent job completed: All employees already have attendance records for {today}.'
            )
        return redirect('attendance:list')

    # GET → show confirmation page
    today = timezone.localdate()
    now_time = timezone.localtime().time()
    employees = User.objects.filter(is_active=True).exclude(role='owner')
    existing_ids = set(
        AttendanceRecord.objects.filter(date=today)
        .values_list('employee_id', flat=True)
    )
    pending_employees = [e for e in employees if e.id not in existing_ids]

    return render(request, 'attendance/run_auto_absent.html', {
        'today': today,
        'now_time': now_time,
        'absent_cutoff': ABSENT_CUTOFF,
        'pending_employees': pending_employees,
        'pending_count': len(pending_employees),
    })
