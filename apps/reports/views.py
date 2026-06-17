from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import HttpResponse
from django import forms
from .models import DailyReport
from apps.accounts.models import User
from apps.attendance.models import AttendanceRecord
from apps.tasks.models import Task
import datetime


class DailyReportForm(forms.ModelForm):
    class Meta:
        model = DailyReport
        fields = ['tasks_completed', 'tasks_pending', 'plan_for_tomorrow', 'issues_blockers']
        widgets = {
            'tasks_completed': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 4,
                'placeholder': 'List the tasks you completed today...'
            }),
            'tasks_pending': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'List tasks still pending...'
            }),
            'plan_for_tomorrow': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'What do you plan to work on tomorrow?'
            }),
            'issues_blockers': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Any issues or blockers? (optional)'
            }),
        }


@login_required
def submit_report_view(request):
    today = timezone.localdate()
    existing = DailyReport.objects.filter(employee=request.user, date=today).first()

    if request.method == 'POST':
        form = DailyReportForm(request.POST, instance=existing)
        if form.is_valid():
            report = form.save(commit=False)
            report.employee = request.user
            report.date = today
            report.save()
            messages.success(request, 'Daily report submitted! You can now check out.')
            return redirect('attendance:mark')
    else:
        form = DailyReportForm(instance=existing)

    return render(request, 'reports/submit_report.html', {
        'form': form, 'today': today, 'existing': existing
    })


@login_required
def report_list_view(request):
    date_str = request.GET.get('date', str(timezone.localdate()))
    employee_id = request.GET.get('employee', '')

    try:
        filter_date = datetime.date.fromisoformat(date_str)
    except (ValueError, TypeError):
        filter_date = timezone.localdate()

    user = request.user
    if user.is_owner:
        reports = DailyReport.objects.filter(date=filter_date).select_related('employee')
        employees = User.objects.filter(is_active=True).exclude(role='owner')
    elif user.is_team_leader:
        team_ids = user.team_members.values_list('id', flat=True)
        reports = DailyReport.objects.filter(date=filter_date, employee_id__in=team_ids).select_related('employee')
        employees = User.objects.filter(id__in=team_ids, is_active=True)
    else:
        reports = DailyReport.objects.filter(date=filter_date, employee=user)
        employees = User.objects.filter(id=user.id)

    if employee_id:
        reports = reports.filter(employee_id=employee_id)

    return render(request, 'reports/report_list.html', {
        'reports': reports, 'filter_date': filter_date,
        'employees': employees, 'employee_filter': employee_id,
    })


@login_required
def export_attendance_pdf(request):
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.units import inch

    date_str = request.GET.get('date', str(timezone.localdate()))
    try:
        filter_date = datetime.date.fromisoformat(date_str)
    except (ValueError, TypeError):
        filter_date = timezone.localdate()

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="attendance_{filter_date}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle('Title', fontSize=18, spaceAfter=12,
                                  fontName='Helvetica-Bold', textColor=colors.HexColor('#0F172A'))
    elements.append(Paragraph(f'Attendance Report — {filter_date.strftime("%B %d, %Y")}', title_style))
    elements.append(Spacer(1, 0.2 * inch))

    records = AttendanceRecord.objects.filter(date=filter_date).select_related('employee').order_by('employee__first_name')

    data = [['#', 'Employee Name', 'Position', 'Check In', 'Check Out', 'Duration', 'Status']]
    for i, record in enumerate(records, 1):
        data.append([
            str(i),
            record.employee.full_name,
            record.employee.position or '—',
            record.check_in_time.strftime('%I:%M %p') if record.check_in_time else '—',
            record.check_out_time.strftime('%I:%M %p') if record.check_out_time else '—',
            record.duration,
            record.get_status_display(),
        ])

    if len(data) == 1:
        data.append(['', 'No records found', '', '', '', '', ''])

    table = Table(data, colWidths=[0.4*inch, 2*inch, 1.8*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.2*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(table)
    doc.build(elements)
    return response


@login_required
def export_attendance_excel(request):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

    date_str = request.GET.get('date', str(timezone.localdate()))
    try:
        filter_date = datetime.date.fromisoformat(date_str)
    except (ValueError, TypeError):
        filter_date = timezone.localdate()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f'Attendance {filter_date}'

    header_font = Font(bold=True, color='FFFFFF', size=11)
    header_fill = PatternFill(start_color='0F172A', end_color='0F172A', fill_type='solid')
    header_align = Alignment(horizontal='center', vertical='center')

    headers = ['#', 'Employee Name', 'Position', 'Check In', 'Check Out', 'Duration', 'Status']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align

    records = AttendanceRecord.objects.filter(date=filter_date).select_related('employee').order_by('employee__first_name')
    for row_num, record in enumerate(records, 2):
        ws.cell(row=row_num, column=1, value=row_num - 1)
        ws.cell(row=row_num, column=2, value=record.employee.full_name)
        ws.cell(row=row_num, column=3, value=record.employee.position or '—')
        ws.cell(row=row_num, column=4, value=record.check_in_time.strftime('%I:%M %p') if record.check_in_time else '—')
        ws.cell(row=row_num, column=5, value=record.check_out_time.strftime('%I:%M %p') if record.check_out_time else '—')
        ws.cell(row=row_num, column=6, value=record.duration)
        ws.cell(row=row_num, column=7, value=record.get_status_display())

    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = max(12, max_len + 4)

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="attendance_{filter_date}.xlsx"'
    wb.save(response)
    return response


@login_required
def report_delete_view(request, pk):
    report = get_object_or_404(DailyReport, pk=pk)
    # Authorized if Owner, or TL of the employee
    is_authorized = request.user.is_owner or (
        request.user.is_team_leader and report.employee.team_leader == request.user
    )
    if not is_authorized:
        messages.error(request, "You do not have permission to delete this report.")
        return redirect('reports:list')

    if request.method == 'POST':
        emp_name = report.employee.full_name
        report_date = report.date.strftime('%B %d, %Y')
        report.delete()
        messages.success(request, f'Daily report of "{emp_name}" for {report_date} deleted successfully.')
        return redirect('reports:list')

    return render(request, 'reports/report_confirm_delete.html', {'report': report})

