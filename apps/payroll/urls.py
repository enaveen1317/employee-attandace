from django.urls import path
from . import views

urlpatterns = [
    path('', views.payroll_dashboard, name='payroll_dashboard'),
    path('payslip/<int:pk>/pdf/', views.payslip_pdf, name='payslip_pdf'),
]
