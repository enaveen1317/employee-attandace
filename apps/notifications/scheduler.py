from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from django_apscheduler.jobstores import DjangoJobStore
import logging

logger = logging.getLogger(__name__)

_scheduler_started = False


def send_morning_summary_job():
    from .services import send_morning_summary
    send_morning_summary()


def start_scheduler():
    global _scheduler_started
    if _scheduler_started:
        return
    scheduler = BackgroundScheduler(timezone='Asia/Kolkata')
    scheduler.add_jobstore(DjangoJobStore(), 'default')
    scheduler.add_job(
        send_morning_summary_job,
        trigger=CronTrigger(hour=9, minute=0, timezone='Asia/Kolkata'),
        id='morning_summary',
        name='Morning Summary Email',
        replace_existing=True,
    )
    scheduler.start()
    _scheduler_started = True
    logger.info('APScheduler started — morning summary scheduled at 9:00 AM IST.')
