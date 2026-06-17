from rest_framework import serializers
from .models import AttendanceRecord, LeaveRequest
from apps.accounts.serializers import UserSerializer

class AttendanceRecordSerializer(serializers.ModelSerializer):
    employee_details = UserSerializer(source='employee', read_only=True)
    
    class Meta:
        model = AttendanceRecord
        fields = '__all__'

class LeaveRequestSerializer(serializers.ModelSerializer):
    employee_details = UserSerializer(source='employee', read_only=True)
    
    class Meta:
        model = LeaveRequest
        fields = '__all__'
