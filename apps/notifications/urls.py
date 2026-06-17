from django.urls import path
from . import views

urlpatterns = [
    path('', views.notification_list, name='notification_list'),
    path('api/latest/', views.api_get_notifications, name='api_get_notifications'),
    path('api/mark-read/<int:pk>/', views.api_mark_read, name='api_mark_read'),
]
