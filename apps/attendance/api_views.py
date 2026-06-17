from rest_framework import viewsets, permissions
from .models import AttendanceRecord, LeaveRequest
from .serializers import AttendanceRecordSerializer, LeaveRequestSerializer

class AttendanceRecordViewSet(viewsets.ModelViewSet):
    queryset = AttendanceRecord.objects.all()
    serializer_class = AttendanceRecordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_owner:
            return AttendanceRecord.objects.all()
        elif user.is_team_leader:
            return AttendanceRecord.objects.filter(employee__team_leader=user) | AttendanceRecord.objects.filter(employee=user)
        return AttendanceRecord.objects.filter(employee=user)

class LeaveRequestViewSet(viewsets.ModelViewSet):
    queryset = LeaveRequest.objects.all()
    serializer_class = LeaveRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_owner:
            return LeaveRequest.objects.all()
        elif user.is_team_leader:
            return LeaveRequest.objects.filter(employee__team_leader=user) | LeaveRequest.objects.filter(employee=user)
        return LeaveRequest.objects.filter(employee=user)
