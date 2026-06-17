from django import forms
from .models import Task, TaskUpdate
from apps.accounts.models import User


class TaskCreateForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to', 'assigned_date',
                  'expected_completion_date', 'priority', 'github_link']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Task title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'assigned_to': forms.Select(attrs={'class': 'form-select'}),
            'assigned_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expected_completion_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'github_link': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://github.com/...'}),
        }

    def __init__(self, *args, **kwargs):
        tl_user = kwargs.pop('tl_user', None)
        super().__init__(*args, **kwargs)
        if tl_user and tl_user.is_team_leader:
            self.fields['assigned_to'].queryset = tl_user.team_members.filter(is_active=True)
        else:
            self.fields['assigned_to'].queryset = User.objects.filter(
                is_active=True, role='employee'
            )
        self.fields['assigned_to'].empty_label = 'Select Employee'


class TaskUpdateForm(forms.ModelForm):
    class Meta:
        model = TaskUpdate
        fields = ['note', 'new_status', 'new_progress', 'attachment', 'screenshot']
        widgets = {
            'note': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 4,
                'placeholder': 'Describe what you worked on...'
            }),
            'new_status': forms.Select(attrs={'class': 'form-select'}),
            'new_progress': forms.Select(attrs={'class': 'form-select'}),
            'attachment': forms.FileInput(attrs={'class': 'form-control'}),
            'screenshot': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }


class TaskEditForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'expected_completion_date', 'priority', 'status', 'github_link']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'expected_completion_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'github_link': forms.URLInput(attrs={'class': 'form-control'}),
        }
