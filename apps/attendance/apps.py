from django.apps import AppConfig
import sys


class AttendanceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.attendance'
    label = 'attendance'

    def ready(self):
        """Start the background scheduler only when the server is running."""
        # Don't start the scheduler during management commands (migrate, shell, etc.)
        # or when running tests.
        excluded_commands = {
            'migrate', 'makemigrations', 'collectstatic', 'shell',
            'test', 'createsuperuser', 'mark_auto_absent',
        }
        if len(sys.argv) > 1 and sys.argv[1] in excluded_commands:
            return

        try:
            from .scheduler import start_scheduler
            start_scheduler()
        except Exception as e:
            import logging
            logging.getLogger(__name__).warning(
                f"[AutoAbsent] Could not start scheduler: {e}"
            )
