from django.core.mail import send_mail
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


def send_email_notification(to_email, subject, message):
    """Send email notification."""
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[to_email],
            fail_silently=False,
        )
        logger.info(f'Email sent to {to_email}: {subject}')
    except Exception as e:
        logger.error(f'Failed to send email to {to_email}: {e}')


def notify_late_arrival(employee, check_in_time):
    """Notify TL when employee arrives late."""
    tl = employee.team_leader
    if tl and tl.email:
        subject = f'[Late Arrival] {employee.full_name}'
        message = (
            f'Dear {tl.full_name},\n\n'
            f'{employee.full_name} ({employee.position}) checked in late at '
            f'{check_in_time.strftime("%I:%M %p")} today.\n\n'
            f'Dashboard: {settings.SITE_URL}/dashboard/\n\n'
            f'— Employee Tracker System'
        )
        send_email_notification(tl.email, subject, message)


def notify_leave_request(leave):
    """Notify TL when employee submits a leave request."""
    tl = leave.employee.team_leader
    if tl and tl.email:
        subject = f'[Leave Request] {leave.employee.full_name} — {leave.get_leave_type_display()}'
        message = (
            f'Dear {tl.full_name},\n\n'
            f'{leave.employee.full_name} has submitted a leave request.\n\n'
            f'Type: {leave.get_leave_type_display()}\n'
            f'Date: {leave.date}\n'
            f'Reason: {leave.reason}\n\n'
            f'Please review: {settings.SITE_URL}/attendance/leave/approvals/\n\n'
            f'— Employee Tracker System'
        )
        send_email_notification(tl.email, subject, message)


def notify_leave_reviewed(leave):
    """Notify employee when their leave is approved/rejected."""
    if leave.employee.email:
        status_text = leave.get_status_display()
        subject = f'[Leave Request {status_text}] {leave.get_leave_type_display()}'
        message = (
            f'Dear {leave.employee.full_name},\n\n'
            f'Your leave request for {leave.date} has been {status_text.lower()}.\n\n'
            f'Type: {leave.get_leave_type_display()}\n'
            f'Reviewed by: {leave.reviewed_by.full_name if leave.reviewed_by else "—"}\n'
        )
        if leave.review_comment:
            message += f'Comment: {leave.review_comment}\n'
        message += f'\n— Employee Tracker System'
        send_email_notification(leave.employee.email, subject, message)


def send_morning_summary():
    """Send morning summary to the owner (called by APScheduler)."""
    from apps.accounts.models import User
    from apps.attendance.models import AttendanceRecord
    from apps.tasks.models import Task
    from django.utils import timezone

    today = timezone.localdate()
    total = User.objects.filter(is_active=True).exclude(role='owner').count()
    present = AttendanceRecord.objects.filter(date=today, status__in=['present', 'late', 'wfh']).count()
    absent = AttendanceRecord.objects.filter(date=today, status='absent').count()
    pending_tasks = Task.objects.filter(status__in=['not_started', 'in_progress']).count()

    owners = User.objects.filter(role='owner', is_active=True)
    for owner in owners:
        if owner.email:
            subject = f'[Morning Summary] {today.strftime("%B %d, %Y")} — Employee Attendance'
            message = (
                f'Good Morning {owner.full_name}!\n\n'
                f'📊 Today\'s Attendance Summary ({today.strftime("%B %d, %Y")}):\n\n'
                f'👥 Total Employees: {total}\n'
                f'✅ Present: {present}\n'
                f'❌ Absent: {absent}\n'
                f'📋 Pending Tasks: {pending_tasks}\n\n'
                f'🔗 Dashboard: {settings.SITE_URL}/dashboard/\n\n'
                f'— Employee Tracker System'
            )
            send_email_notification(owner.email, subject, message)
