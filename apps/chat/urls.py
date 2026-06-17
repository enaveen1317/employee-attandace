from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_home, name='chat_home'),
    path('<int:pk>/', views.chat_window, name='chat_window'),
    path('api/get/<int:pk>/', views.api_get_messages, name='api_get_messages'),
    path('api/send/<int:pk>/', views.api_send_message, name='api_send_message'),
]
