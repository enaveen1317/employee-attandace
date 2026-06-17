"""
Scheduler: auto_absent_scheduler.py
-------------------------------------
Registers a daily 10:30 AM job with APScheduler (django_apscheduler).
Import this in attendance/apps.py → ready() so it auto-starts with Django.
"""
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import DjangoJobStore
from django_apscheduler.models import DjangoJobExecution
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)

_scheduler = None


def mark_absent_job():
    """The actual job function called by APScheduler at 10:30 AM every weekday."""
    import datetime
    from django.utils import timezone
    from apps.attendance.models import AttendanceRecord, LeaveRequest
    from apps.accounts.models import User

    ABSENT_CUTOFF = datetime.time(10, 30)
    today = timezone.localdate()

    logger.info(f"[AutoAbsent] Running auto-absent job for {today}")

    employees = User.objects.filter(is_active=True).exclude(role='owner')

    existing_ids = set(
        AttendanceRecord.objects.filter(date=today)
        .values_list('employee_id', flat=True)
    )

    # Employees on approved leave today
    on_leave_ids = set(
        LeaveRequest.objects.filter(
            date__lte=today,
            end_date__isnull=True,
            date=today,
            status='approved',
        ).values_list('employee_id', flat=True)
    )
    on_leave_ids |= set(
        LeaveRequest.objects.filter(
            date__lte=today,
            end_date__gte=today,
            status='approved',
        ).values_list('employee_id', flat=True)
    )

    count = 0
    for emp in employees:
        if emp.id in on_leave_ids:
            continue
        if emp.id in existing_ids:
            # Already has a record (present / late / wfh / leave / absent)
            continue
        # No record at all — mark absent
        AttendanceRecord.objects.create(
            employee=emp,
            date=today,
            status='absent',
            notes=f'Auto-marked absent: no check-in by {ABSENT_CUTOFF.strftime("%I:%M %p")}.',
        )
        count += 1
        logger.info(f"[AutoAbsent] Marked absent: {emp.full_name}")

    logger.info(f"[AutoAbsent] Done. {count} employee(s) marked absent for {today}.")


def start_scheduler():
    """Start the APScheduler with the auto-absent job. Called once from apps.py."""
    global _scheduler
    if _scheduler and _scheduler.running:
        return

    _scheduler = BackgroundScheduler(timezone="Asia/Kolkata")
    _scheduler.add_jobstore(DjangoJobStore(), "default")

    # ── Daily at 10:30 AM IST, Monday–Saturday ─────────────────────────────────
    _scheduler.add_job(
        mark_absent_job,
        trigger=CronTrigger(
            hour=10,
            minute=30,
            day_of_week="mon-sat",   # skip Sundays; adjust if needed
            timezone="Asia/Kolkata",
        ),
        id="auto_mark_absent",
        name="Auto Mark Absent @ 10:30 AM",
        replace_existing=True,
        max_instances=1,
        misfire_grace_time=300,  # 5-minute window
    )

    try:
        _scheduler.start()
        logger.info("[AutoAbsent] Scheduler started — auto-absent job registered at 10:30 AM IST.")
    except Exception as e:
        logger.error(f"[AutoAbsent] Failed to start scheduler: {e}")


def stop_scheduler():
    """Gracefully stop the scheduler."""
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("[AutoAbsent] Scheduler stopped.")
