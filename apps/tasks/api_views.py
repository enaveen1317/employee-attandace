from rest_framework import viewsets, permissions
from .models import Task
from .serializers import TaskSerializer

class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_owner:
            return Task.objects.all()
        elif user.is_team_leader:
            return Task.objects.filter(assigned_to__team_leader=user) | Task.objects.filter(assigned_to=user)
        return Task.objects.filter(assigned_to=user)
