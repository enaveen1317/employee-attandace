from django.db import models
from django.conf import settings
from django.utils import timezone


class DailyReport(models.Model):
    employee = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='daily_reports'
    )
    date = models.DateField(default=timezone.now)
    tasks_completed = models.TextField(help_text='Tasks you completed today')
    tasks_pending = models.TextField(help_text='Tasks still pending')
    plan_for_tomorrow = models.TextField(help_text='What you plan to do tomorrow')
    issues_blockers = models.TextField(blank=True, help_text='Any issues or blockers')
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['employee', 'date']
        ordering = ['-date', 'employee__first_name']

    def __str__(self):
        return f"EOD Report - {self.employee.full_name} - {self.date}"
