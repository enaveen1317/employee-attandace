from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ('owner', 'Owner/Admin'),
        ('team_leader', 'Team Leader'),
        ('employee', 'Employee'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee')
    phone = models.CharField(max_length=20, blank=True)
    profile_photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True)
    position = models.CharField(max_length=100, blank=True)
    department_name = models.CharField(max_length=100, blank=True, help_text="Old department field, migrating to ForeignKey")
    department = models.ForeignKey('core.Department', on_delete=models.SET_NULL, null=True, blank=True, related_name='employees')
    shift = models.ForeignKey('attendance.Shift', on_delete=models.SET_NULL, null=True, blank=True, related_name='employees')
    
    STATUS_CHOICES = [
        ('online', 'Online'),
        ('break', 'Break'),
        ('offline', 'Offline'),
    ]
    current_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='offline')
    date_joined_company = models.DateField(null=True, blank=True)
    team_leader = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='team_members', limit_choices_to={'role': 'team_leader'}
    )
    bio = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    # Profile Extenstions
    skills = models.TextField(blank=True, help_text="Comma separated skills")
    contact_details = models.TextField(blank=True)
    
    # STATUS_CHOICES and current_status removed from here since they are above

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_owner(self):
        return self.role == 'owner'

    @property
    def is_team_leader(self):
        return self.role == 'team_leader'

    @property
    def is_employee(self):
        return self.role == 'employee'

    @property
    def full_name(self):
        return self.get_full_name() or self.username

    def get_photo_url(self):
        if self.profile_photo:
            return self.profile_photo.url
        return f"https://ui-avatars.com/api/?name={self.full_name}&background=0EA5E9&color=fff&size=128"
