from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('', views.attendance_list_view, name='list'),
    path('mark/', views.mark_attendance_view, name='mark'),
    path('leave/', views.leave_request_view, name='leave_request'),
    path('leave/approvals/', views.leave_approval_view, name='leave_approval'),
    path('leave/<int:pk>/review/', views.review_leave_view, name='leave_review'),
    path('<int:pk>/delete/', views.attendance_delete_view, name='delete'),
    path('leave/<int:pk>/delete/', views.leave_delete_view, name='leave_delete'),
    path('qr/', views.qr_scan_view, name='qr_scan'),
    path('face/', views.face_scan_view, name='face_scan'),
    # Manual trigger for the auto-absent job (owner only)
    path('run-auto-absent/', views.run_auto_absent_view, name='run_auto_absent'),
]
