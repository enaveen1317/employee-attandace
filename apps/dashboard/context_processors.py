from django.utils import timezone


def global_context(request):
    """Provide common context variables to all templates."""
    context = {
        'today': timezone.localdate(),
        'pending_leave_count': 0,
    }
    if request.user.is_authenticated:
        try:
            from apps.attendance.models import LeaveRequest
            if request.user.is_team_leader:
                team_ids = request.user.team_members.values_list('id', flat=True)
                context['pending_leave_count'] = LeaveRequest.objects.filter(
                    status='pending', employee_id__in=team_ids
                ).count()
            elif request.user.is_owner:
                context['pending_leave_count'] = LeaveRequest.objects.filter(
                    status='pending'
                ).count()
        except Exception:
            pass
    return context
