from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.dashboard.views import home_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('apps.accounts.urls')),
    path('attendance/', include('apps.attendance.urls')),
    path('tasks/', include('apps.tasks.urls')),
    path('reports/', include('apps.reports.urls')),
    path('dashboard/', include('apps.dashboard.urls')),
    path('notifications/', include('apps.notifications.urls')),
    path('core/', include('apps.core.urls')),
    path('payroll/', include('apps.payroll.urls')),
    path('announcements/', include('apps.announcements.urls')),
    path('chat/', include('apps.chat.urls')),
    path('api/', include('config.api_urls')),
    path('', home_view, name='root'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
