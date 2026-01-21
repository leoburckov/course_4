from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

from .views import (
    RegisterView,
    CustomTokenObtainPairView,
    UserProfileView,
    CheckTelegramView,
)

urlpatterns = [
    # Регистрация и аутентификация
    path('register/', RegisterView.as_view(), name='register'),
    path('token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('token/verify/', TokenVerifyView.as_view(), name='token_verify'),

    # Профиль пользователя
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('telegram/', CheckTelegramView.as_view(), name='telegram'),
]
