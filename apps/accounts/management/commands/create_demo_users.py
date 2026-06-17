"""
Management command to create demo users for testing.
Usage: python manage.py create_demo_users
"""
from django.core.management.base import BaseCommand
from apps.accounts.models import User


class Command(BaseCommand):
    help = 'Create demo users (owner, team_leader, employees) for testing'

    def handle(self, *args, **kwargs):
        # Owner
        owner, created = User.objects.get_or_create(
            username='owner',
            defaults={
                'first_name': 'Rajesh',
                'last_name': 'Kumar',
                'email': 'owner@company.com',
                'role': 'owner',
                'position': 'CEO',
                'department': 'Management',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            owner.set_password('owner123')
            owner.save()
            self.stdout.write(self.style.SUCCESS('[OK] Created owner: owner / owner123'))
        else:
            self.stdout.write('[INFO] Owner already exists')

        # Team Leader
        tl, created = User.objects.get_or_create(
            username='teamleader',
            defaults={
                'first_name': 'Priya',
                'last_name': 'Sharma',
                'email': 'tl@company.com',
                'role': 'team_leader',
                'position': 'Team Leader',
                'department': 'Engineering',
            }
        )
        if created:
            tl.set_password('tl123')
            tl.save()
            self.stdout.write(self.style.SUCCESS('[OK] Created team leader: teamleader / tl123'))
        else:
            self.stdout.write('[INFO] Team leader already exists')

        # Employees
        employees_data = [
            ('employee1', 'Amit', 'Singh', 'amit@company.com', 'Frontend Developer', 'amit123'),
            ('employee2', 'Sneha', 'Patel', 'sneha@company.com', 'Backend Developer', 'sneha123'),
            ('employee3', 'Rahul', 'Verma', 'rahul@company.com', 'UI/UX Designer', 'rahul123'),
        ]
        for username, first, last, email, position, password in employees_data:
            emp, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': first,
                    'last_name': last,
                    'email': email,
                    'role': 'employee',
                    'position': position,
                    'department': 'Engineering',
                    'team_leader': tl,
                }
            )
            emp.set_password(password)
            emp.save()
            self.stdout.write(self.style.SUCCESS(f'[OK] Created/Updated employee: {username} / {password}'))

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('Demo users ready!'))
        self.stdout.write('')
        self.stdout.write('Login credentials:')
        self.stdout.write('  Owner       -> username: owner       / password: owner123')
        self.stdout.write('  Team Leader -> username: teamleader  / password: tl123')
        self.stdout.write('  Employees   -> username: employee1/2/3 / password: amit123/sneha123/rahul123')

