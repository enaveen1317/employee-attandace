from rest_framework import viewsets, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from apps.accounts.models import User
from apps.attendance.models import AttendanceRecord
from apps.tasks.models import Task

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def dashboard_stats(request):
    today = timezone.localdate()
    
    attendance_today = AttendanceRecord.objects.filter(date=today)
    present_count = attendance_today.filter(status='present').count()
    late_count = attendance_today.filter(status='late').count()
    absent_count = attendance_today.filter(status='absent').count()
    leave_count = attendance_today.filter(status='leave').count()
    wfh_count = attendance_today.filter(status='wfh').count()

    all_tasks = Task.objects.all()
    completed_tasks = all_tasks.filter(status='completed').count()
    pending_tasks = all_tasks.filter(status__in=['not_started', 'in_progress']).count()
    blocked_tasks = all_tasks.filter(status='blocked').count()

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

    return Response({
        'attendance': {
            'present': present_count,
            'late': late_count,
            'absent': absent_count,
            'leave': leave_count,
            'wfh': wfh_count,
        },
        'tasks': {
            'completed': completed_tasks,
            'pending': pending_tasks,
            'blocked': blocked_tasks,
        },
        'ai_summary': ai_summary,
        'total_employees': User.objects.filter(is_active=True).exclude(role='owner').count()
    })
