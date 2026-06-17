from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Salary, Payslip
from django.contrib.auth import get_user_model

User = get_user_model()

@login_required
def payroll_dashboard(request):
    if request.user.is_owner:
        salaries = Salary.objects.all()
        payslips = Payslip.objects.all().order_by('-month')
    else:
        salaries = Salary.objects.filter(employee=request.user)
        payslips = Payslip.objects.filter(employee=request.user).order_by('-month')

    return render(request, 'payroll/payroll_dashboard.html', {
        'salaries': salaries,
        'payslips': payslips
    })

@login_required
def payslip_pdf(request, pk):
    if request.user.is_owner:
        payslip = get_object_or_404(Payslip, pk=pk)
    else:
        payslip = get_object_or_404(Payslip, pk=pk, employee=request.user)
    
    return render(request, 'payroll/payslip_pdf.html', {'payslip': payslip})
