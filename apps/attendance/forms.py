from django import forms
from .models import AttendanceRecord, LeaveRequest


class AttendanceForm(forms.ModelForm):
    class Meta:
        model = AttendanceRecord
        fields = ['status', 'notes']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class LeaveRequestForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ['date', 'end_date', 'leave_type', 'reason']
        widgets = {
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'leave_type': forms.Select(attrs={'class': 'form-select'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 4,
                                            'placeholder': 'Please explain your reason...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # For ChoiceFields, we update the choices to replace the empty label
        choices = self.fields['leave_type'].choices
        if choices and choices[0][0] == '':
            self.fields['leave_type'].choices = [('', 'Select Leave Type')] + choices[1:]


class LeaveReviewForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ['status', 'review_comment']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'},
                                   choices=[('approved', 'Approved'), ('rejected', 'Rejected')]),
            'review_comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
