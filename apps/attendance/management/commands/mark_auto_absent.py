"""
Management command: mark_auto_absent
-------------------------------------
Runs at 10:30 AM daily (via APScheduler or cron).
For every active employee who has NO attendance record today
(i.e. never checked in), creates an 'absent' record automatically.

Usage:
    python manage.py mark_auto_absent
    python manage.py mark_auto_absent --date 2024-06-15   # backfill a date
    python manage.py mark_auto_absent --dry-run            # preview without saving
"""
import datetime
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.attendance.models import AttendanceRecord
from apps.accounts.models import User


# ── Configurable thresholds ────────────────────────────────────────────────────
LATE_CUTOFF   = datetime.time(10, 0)   # after 10:00 AM  → Late
ABSENT_CUTOFF = datetime.time(10, 30)  # after 10:30 AM with NO check-in → Absent


class Command(BaseCommand):
    help = (
        'Auto-mark absent for employees who have not checked in by 10:30 AM. '
        'Employees who checked in between 10:00–10:30 are already marked Late '
        'by the check-in view. This command handles those who never opened the app.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--date',
            type=str,
            default=None,
            help='Date to process in YYYY-MM-DD format (default: today)',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            default=False,
            help='Preview which employees would be marked absent without saving.',
        )

    def handle(self, *args, **options):
        # ── 1. Resolve target date ─────────────────────────────────────────────
        if options['date']:
            try:
                target_date = datetime.date.fromisoformat(options['date'])
            except ValueError:
                self.stderr.write(self.style.ERROR(
                    f"Invalid date format: '{options['date']}'. Use YYYY-MM-DD."
                ))
                return
        else:
            target_date = timezone.localdate()

        now_time = timezone.localtime().time()
        dry_run  = options['dry_run']

        self.stdout.write(self.style.MIGRATE_HEADING(
            f"\n{'[DRY RUN] ' if dry_run else ''}Auto-Absent Job — {target_date} @ {now_time.strftime('%H:%M')}"
        ))

        # ── 2. Guard: only run after the absent cutoff on today's date ─────────
        if target_date == timezone.localdate() and now_time < ABSENT_CUTOFF:
            self.stdout.write(self.style.WARNING(
                f"  ⚠  Current time ({now_time.strftime('%H:%M')}) is before "
                f"the absent cutoff ({ABSENT_CUTOFF.strftime('%H:%M')}). "
                f"Skipping — nothing to do yet."
            ))
            return

        # ── 3. Get all active non-owner employees ──────────────────────────────
        employees = User.objects.filter(is_active=True).exclude(role='owner')

        # ── 4. Find employees who already have a record for this date ──────────
        existing_ids = set(
            AttendanceRecord.objects.filter(date=target_date)
            .values_list('employee_id', flat=True)
        )

        # ── 5. Also skip employees with an approved leave for this date ─────────
        from apps.attendance.models import LeaveRequest
        on_leave_ids = set(
            LeaveRequest.objects.filter(
                date__lte=target_date,
                status='approved',
            ).filter(
                # Single-day or start of multi-day
                end_date__isnull=True,
                date=target_date,
            ).values_list('employee_id', flat=True)
        )
        # Multi-day leaves
        on_leave_ids |= set(
            LeaveRequest.objects.filter(
                date__lte=target_date,
                end_date__gte=target_date,
                status='approved',
            ).values_list('employee_id', flat=True)
        )

        # ── 6. Process ─────────────────────────────────────────────────────────
        marked_absent  = []
        already_marked = []
        on_leave_list  = []
        skipped        = []

        for emp in employees:
            if emp.id in on_leave_ids:
                on_leave_list.append(emp)
                continue

            if emp.id in existing_ids:
                # Already has a record — check if it's a valid present/late/wfh
                record = AttendanceRecord.objects.get(employee=emp, date=target_date)
                if record.status in ('present', 'late', 'leave', 'wfh'):
                    already_marked.append(emp)
                    continue
                # If still 'absent' with no check_in (e.g. default from get_or_create)
                # we leave it — it was already auto-created as absent
                skipped.append(emp)
                continue

            # ── No record at all → create Absent ──────────────────────────────
            marked_absent.append(emp)
            if not dry_run:
                AttendanceRecord.objects.create(
                    employee=emp,
                    date=target_date,
                    status='absent',
                    notes=f'Auto-marked absent: no check-in by {ABSENT_CUTOFF.strftime("%I:%M %p")}.',
                )

        # ── 7. Summary output ──────────────────────────────────────────────────
        self.stdout.write("")
        if marked_absent:
            self.stdout.write(self.style.ERROR(
                f"  [ABSENT] Marked ABSENT ({len(marked_absent)}):"
            ))
            for emp in marked_absent:
                flag = " [NOT SAVED - dry run]" if dry_run else ""
                self.stdout.write(f"       * {emp.full_name} ({emp.email}){flag}")
        else:
            self.stdout.write(self.style.SUCCESS("  [OK] No new absentees."))

        if already_marked:
            self.stdout.write(self.style.SUCCESS(
                f"  [OK] Already checked in ({len(already_marked)}): "
                + ", ".join(e.full_name for e in already_marked)
            ))

        if on_leave_list:
            self.stdout.write(self.style.NOTICE(
                f"  [INFO] On approved leave ({len(on_leave_list)}): "
                + ", ".join(e.full_name for e in on_leave_list)
            ))

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS(
            f"  Done. {len(marked_absent)} employee(s) auto-marked absent for {target_date}."
        ))
