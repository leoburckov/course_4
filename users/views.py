from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model

from .serializers import UserSerializer, CustomTokenObtainPairSerializer, UserProfileSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """
    Регистрация нового пользователя.

    POST /api/users/register/
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Получение JWT токенов (авторизация).

    POST /api/token/
    """
    serializer_class = CustomTokenObtainPairSerializer


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Получение и обновление профиля пользователя.

    GET, PUT, PATCH /api/users/profile/
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class CheckTelegramView(APIView):
    """
    Проверка и установка Telegram Chat ID.

    POST /api/users/telegram/
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        chat_id = request.data.get('chat_id')

        if not chat_id:
            return Response(
                {'error': 'chat_id обязателен'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = request.user
        user.telegram_chat_id = chat_id
        user.save()

        return Response({
            'message': 'Telegram Chat ID успешно сохранен',
            'chat_id': chat_id
        })
