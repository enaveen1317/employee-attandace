from django.db import models
from django.conf import settings

class Salary(models.Model):
    employee = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='salary_details')
    base_salary = models.DecimalField(max_digits=10, decimal_places=2)
    bank_name = models.CharField(max_length=100, blank=True)
    account_number = models.CharField(max_length=50, blank=True)
    ifsc_code = models.CharField(max_length=20, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.employee.get_full_name() or self.employee.username} - {self.base_salary}"

class Payslip(models.Model):
    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payslips')
    month = models.DateField(help_text="Format: YYYY-MM-01")
    basic_pay = models.DecimalField(max_digits=10, decimal_places=2)
    bonuses = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    net_pay = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        self.net_pay = self.basic_pay + self.bonuses - self.deductions
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Payslip {self.employee.username} - {self.month.strftime('%b %Y')}"
