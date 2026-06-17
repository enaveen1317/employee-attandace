from django.apps import AppConfig


class NotificationsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.notifications'
    label = 'notifications'

    def ready(self):
        # Start APScheduler only after migrations (avoid startup DB errors)
        import sys
        if 'migrate' not in sys.argv and 'makemigrations' not in sys.argv:
            try:
                from django.db import connection
                tables = connection.introspection.table_names()
                if 'django_apscheduler_djangojob' in tables:
                    from .scheduler import start_scheduler
                    start_scheduler()
            except Exception:
                pass
