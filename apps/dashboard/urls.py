from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('owner/', views.owner_dashboard_view, name='owner'),
    path('tl/', views.tl_dashboard_view, name='tl'),
    path('employee/', views.employee_dashboard_view, name='employee'),
    path('analytics/', views.analytics_view, name='analytics'),
    path('leaderboard/', views.leaderboard_view, name='leaderboard'),
    path('calendar/', views.calendar_view, name='calendar'),
    path('api/employee/<int:pk>/', views.employee_modal_data, name='employee_modal'),
]
