from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.http import JsonResponse
from apps.accounts.models import User
from apps.attendance.models import AttendanceRecord, LeaveRequest
from apps.tasks.models import Task
from apps.reports.models import DailyReport


@login_required
def home_view(request):
    """Route to appropriate dashboard based on role."""
    user = request.user
    if user.is_owner:
        return redirect('dashboard:owner')
    elif user.is_team_leader:
        return redirect('dashboard:tl')
    else:
        return redirect('dashboard:employee')


@login_required
def owner_dashboard_view(request):
    if not request.user.is_owner:
        return redirect('dashboard:employee')

    today = timezone.localdate()
    employees = User.objects.filter(is_active=True).exclude(role='owner')
    total_employees = employees.count()

    attendance_today = AttendanceRecord.objects.filter(date=today).select_related('employee')
    present_count = attendance_today.filter(status='present').count()
    late_count = attendance_today.filter(status='late').count()
    absent_count = attendance_today.filter(status='absent').count()
    leave_count = attendance_today.filter(status='leave').count()
    wfh_count = attendance_today.filter(status='wfh').count()

    all_tasks = Task.objects.all()
    completed_tasks = all_tasks.filter(status='completed').count()
    pending_tasks = all_tasks.filter(status__in=['not_started', 'in_progress']).count()
    blocked_tasks = all_tasks.filter(status='blocked').count()

    # Build employee cards data
    employee_cards = []
    for emp in employees:
        att = attendance_today.filter(employee=emp).first()
        today_tasks = Task.objects.filter(assigned_to=emp, assigned_date=today)
        employee_cards.append({
            'user': emp,
            'attendance': att,
            'status': att.get_status_display() if att else 'Not Marked',
            'status_css': att.get_status_badge_class() if att else 'badge-secondary',
            'today_tasks': today_tasks,
            'task_count': today_tasks.count(),
        })

    pending_leaves = LeaveRequest.objects.filter(status='pending').order_by('-submitted_at')[:5]

    # --- AI Insights Generator ---
    ai_summary = ""
    if absent_count > 0:
        ai_summary += f"{absent_count} employee{'s' if absent_count > 1 else ''} absent today. "
    if late_count > 0:
        ai_summary += f"{late_count} arrived late. "
        
    completion_rate = 0
    total_tasks = completed_tasks + pending_tasks + blocked_tasks
    if total_tasks > 0:
        completion_rate = int((completed_tasks / total_tasks) * 100)
    
    if completion_rate < 50:
        ai_summary += f"Task completion rate is low at {completion_rate}%. Consider reviewing blocked tasks."
    elif completion_rate >= 80:
        ai_summary += f"Task completion rate is excellent at {completion_rate}%. Great job team!"
    else:
        ai_summary += f"Task completion rate is at {completion_rate}%."

    context = {
        'today': today,
        'total_employees': total_employees,
        'present_count': present_count,
        'late_count': late_count,
        'absent_count': absent_count,
        'leave_count': leave_count,
        'wfh_count': wfh_count,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'blocked_tasks': blocked_tasks,
        'employee_cards': employee_cards,
        'pending_leaves': pending_leaves,
        'ai_summary': ai_summary,
    }
    return render(request, 'dashboard/owner_dashboard.html', context)


@login_required
def tl_dashboard_view(request):
    if not (request.user.is_team_leader or request.user.is_owner):
        return redirect('dashboard:employee')

    today = timezone.localdate()
    tl = request.user
    team_members = tl.team_members.filter(is_active=True)

    attendance_today = AttendanceRecord.objects.filter(
        date=today, employee__in=team_members
    ).select_related('employee')

    team_cards = []
    for emp in team_members:
        att = attendance_today.filter(employee=emp).first()
        today_tasks = Task.objects.filter(assigned_to=emp, assigned_date=today)
        team_cards.append({
            'user': emp,
            'attendance': att,
            'status': att.get_status_display() if att else 'Not Marked',
            'status_css': att.get_status_badge_class() if att else 'badge-secondary',
            'today_tasks': today_tasks,
        })

    pending_leaves = LeaveRequest.objects.filter(
        status='pending', employee__in=team_members
    ).order_by('-submitted_at')

    my_tasks = Task.objects.filter(assigned_by=tl).order_by('-assigned_date')[:10]

    context = {
        'today': today,
        'team_cards': team_cards,
        'team_count': team_members.count(),
        'present_count': attendance_today.filter(status__in=['present', 'late', 'wfh']).count(),
        'pending_leaves': pending_leaves,
        'my_tasks': my_tasks,
    }
    return render(request, 'dashboard/tl_dashboard.html', context)


@login_required
def employee_dashboard_view(request):
    today = timezone.localdate()
    user = request.user

    attendance = AttendanceRecord.objects.filter(employee=user, date=today).first()
    my_tasks = Task.objects.filter(assigned_to=user).order_by('-assigned_date')[:5]
    today_tasks = Task.objects.filter(assigned_to=user, assigned_date=today)
    my_report = DailyReport.objects.filter(employee=user, date=today).first()
    recent_leaves = LeaveRequest.objects.filter(employee=user).order_by('-submitted_at')[:3]

    context = {
        'today': today,
        'attendance': attendance,
        'my_tasks': my_tasks,
        'today_tasks': today_tasks,
        'my_report': my_report,
        'recent_leaves': recent_leaves,
        'completed_count': Task.objects.filter(assigned_to=user, status='completed').count(),
        'pending_count': Task.objects.filter(assigned_to=user, status__in=['not_started', 'in_progress']).count(),
    }
    return render(request, 'dashboard/employee_dashboard.html', context)


@login_required
def employee_modal_data(request, pk):
    """AJAX endpoint for employee card modal on owner dashboard."""
    employee = get_object_or_404(User, pk=pk)
    today = timezone.localdate()

    from apps.attendance.models import AttendanceRecord
    from apps.tasks.models import Task
    from apps.reports.models import DailyReport

    attendance = AttendanceRecord.objects.filter(employee=employee, date=today).first()
    tasks = Task.objects.filter(assigned_to=employee, assigned_date=today)
    report = DailyReport.objects.filter(employee=employee, date=today).first()

    data = {
        'name': employee.full_name,
        'position': employee.position,
        'department': employee.department,
        'email': employee.email,
        'phone': employee.phone,
        'photo': employee.get_photo_url(),
        'attendance_status': attendance.get_status_display() if attendance else 'Not Marked',
        'check_in': attendance.check_in_time.strftime('%I:%M %p') if (attendance and attendance.check_in_time) else '—',
        'check_out': attendance.check_out_time.strftime('%I:%M %p') if (attendance and attendance.check_out_time) else '—',
        'tasks': [{'title': t.title, 'status': t.get_status_display(), 'priority': t.get_priority_display()} for t in tasks],
        'has_report': report is not None,
        'report_submitted': report.submitted_at.strftime('%I:%M %p') if report else None,
    }
    return JsonResponse(data)


@login_required
def analytics_view(request):
    """View to display charts using Chart.js."""
    from django.db.models import Count, Q
    
    # Calculate Attendance % over last 30 days
    last_30_days = timezone.now().date() - timezone.timedelta(days=30)
    att_qs = AttendanceRecord.objects.filter(date__gte=last_30_days)
    present_count = att_qs.filter(status__in=['present', 'late', 'wfh']).count()
    absent_count = att_qs.filter(status__in=['absent', 'leave']).count()
    
    # Task completion rate
    tasks_qs = Task.objects.all()
    completed_tasks = tasks_qs.filter(status='completed').count()
    total_tasks = tasks_qs.count()
    
    context = {
        'present_count': present_count,
        'absent_count': absent_count,
        'completed_tasks': completed_tasks,
        'pending_tasks': total_tasks - completed_tasks,
    }
    return render(request, 'dashboard/analytics.html', context)


@login_required
def leaderboard_view(request):
    """View to display Employee Ranking."""
    employees = User.objects.filter(is_active=True, role='employee')
    
    leaderboard = []
    for emp in employees:
        completed = Task.objects.filter(assigned_to=emp, status='completed').count()
        present = AttendanceRecord.objects.filter(employee=emp, status__in=['present', 'late', 'wfh']).count()
        leaderboard.append({
            'user': emp,
            'score': completed * 10 + present * 5,
            'completed_tasks': completed,
            'days_present': present
        })
        
    # Sort by score descending
    leaderboard = sorted(leaderboard, key=lambda x: x['score'], reverse=True)
    
    context = {'leaderboard': leaderboard}
    return render(request, 'dashboard/leaderboard.html', context)


@login_required
def calendar_view(request):
    """View to display FullCalendar.js."""
    import json
    
    events = []
    # Fetch tasks as events
    tasks = Task.objects.filter(assigned_to=request.user)
    for task in tasks:
        events.append({
            'title': f"Due: {task.title}",
            'start': task.expected_completion_date.isoformat(),
            'color': '#ef4444' if task.status != 'completed' else '#10b981',
            'url': f"/tasks/{task.id}/"
        })
        
    # Fetch attendance as events
    attendances = AttendanceRecord.objects.filter(employee=request.user)
    for att in attendances:
        color = '#10b981' if att.status in ['present', 'wfh'] else ('#f59e0b' if att.status == 'late' else '#ef4444')
        events.append({
            'title': att.get_status_display(),
            'start': att.date.isoformat(),
            'color': color,
            'url': '/attendance/'
        })

    context = {
        'events_json': json.dumps(events)
    }
    return render(request, 'dashboard/calendar.html', context)
