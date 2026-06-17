from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    # JWT Authentication
    path('auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # App specific APIs
    path('accounts/', include('apps.accounts.api_urls')),
    path('dashboard/', include('apps.dashboard.api_urls')),
    path('tasks/', include('apps.tasks.api_urls')),
    path('attendance/', include('apps.attendance.api_urls')),
]
