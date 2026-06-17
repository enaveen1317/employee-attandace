from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.report_list_view, name='list'),
    path('submit/', views.submit_report_view, name='submit'),
    path('export/attendance/pdf/', views.export_attendance_pdf, name='export_attendance_pdf'),
    path('export/attendance/excel/', views.export_attendance_excel, name='export_attendance_excel'),
    path('<int:pk>/delete/', views.report_delete_view, name='delete'),
]
