from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import AttendanceRecordViewSet, LeaveRequestViewSet

router = DefaultRouter()
router.register(r'records', AttendanceRecordViewSet, basename='attendance')
router.register(r'leaves', LeaveRequestViewSet, basename='leave')

urlpatterns = [
    path('', include(router.urls)),
]
