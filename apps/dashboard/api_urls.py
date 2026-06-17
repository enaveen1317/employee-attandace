from django.urls import path
from .api_views import dashboard_stats

urlpatterns = [
    path('stats/', dashboard_stats, name='api_dashboard_stats'),
]
