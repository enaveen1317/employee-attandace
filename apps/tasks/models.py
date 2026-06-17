from django.db import models
from django.conf import settings
from django.utils import timezone


class Task(models.Model):
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('blocked', 'Blocked'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='assigned_tasks'
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='created_tasks'
    )
    project = models.ForeignKey(
        'core.Project', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='tasks'
    )
    assigned_date = models.DateField(default=timezone.now)
    expected_completion_date = models.DateField()
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    progress = models.IntegerField(default=0, choices=[(0, '0%'), (25, '25%'), (50, '50%'), (75, '75%'), (100, '100%')])
    github_link = models.URLField(blank=True, help_text='GitHub repository link (optional)')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-assigned_date', '-created_at']

    def __str__(self):
        return f"{self.title} → {self.assigned_to.full_name}"

    def get_priority_badge_class(self):
        mapping = {
            'low': 'badge-success',
            'medium': 'badge-warning',
            'high': 'badge-danger',
        }
        return mapping.get(self.priority, 'badge-secondary')

    def get_status_badge_class(self):
        mapping = {
            'not_started': 'badge-secondary',
            'in_progress': 'badge-info',
            'completed': 'badge-success',
            'blocked': 'badge-danger',
        }
        return mapping.get(self.status, 'badge-secondary')

    @property
    def is_overdue(self):
        from datetime import date
        return self.expected_completion_date < date.today() and self.status != 'completed'

    @property
    def latest_update(self):
        return self.updates.order_by('-timestamp').first()


class TaskUpdate(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='updates')
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    note = models.TextField()
    attachment = models.FileField(upload_to='task_attachments/', blank=True, null=True)
    screenshot = models.ImageField(upload_to='task_screenshots/', blank=True, null=True)
    new_status = models.CharField(max_length=20, choices=Task.STATUS_CHOICES, blank=True)
    new_progress = models.IntegerField(null=True, blank=True, choices=[(0, '0%'), (25, '25%'), (50, '50%'), (75, '75%'), (100, '100%')])
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Update on {self.task.title} by {self.updated_by.full_name}"

    def get_new_status_display(self):
        mapping = dict(Task.STATUS_CHOICES)
        return mapping.get(self.new_status, self.new_status)
