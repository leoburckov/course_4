from rest_framework import viewsets, generics, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Habit, HabitCompletion
from .serializers import HabitSerializer, HabitCompletionSerializer, PublicHabitSerializer
from .permissions import IsOwnerOrPublicReadOnly
from .tasks import send_telegram_reminder


class StandardResultsSetPagination(PageNumberPagination):
    """Пагинация по 5 записей на страницу."""
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 100


class HabitViewSet(viewsets.ModelViewSet):
    """ViewSet для привычек текущего пользователя."""

    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrPublicReadOnly]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_pleasant', 'is_public', 'frequency']

    def get_queryset(self):
        """Возвращаем привычки текущего пользователя."""
        return Habit.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """При создании назначаем текущего пользователя."""
        serializer.save(user=self.request.user)

    @swagger_auto_schema(
        method='post',
        operation_description='Отметить привычку как выполненную',
        responses={
            201: HabitCompletionSerializer,
            400: 'Привычка уже выполнена сегодня'
        }
    )
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Отметить привычку как выполненную."""
        habit = self.get_object()

        # Проверяем, не выполнена ли уже сегодня
        from django.utils import timezone
        from datetime import datetime, date

        today = timezone.now().date()
        today_completions = HabitCompletion.objects.filter(
            habit=habit,
            completed_at__date=today
        )

        if today_completions.exists():
            return Response(
                {'error': 'Привычка уже выполнена сегодня'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Создаем отметку о выполнении
        completion = HabitCompletion.objects.create(
            habit=habit,
            is_completed=True
        )

        # Обновляем last_completed у привычки
        habit.last_completed = timezone.now()
        habit.save()

        serializer = HabitCompletionSerializer(completion)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PublicHabitListView(generics.ListAPIView):
    """Список публичных привычек."""

    serializer_class = PublicHabitSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        """Возвращаем только публичные привычки."""
        return Habit.objects.filter(is_public=True)


class HabitCompletionViewSet(viewsets.ModelViewSet):
    """ViewSet для отметок о выполнении."""

    serializer_class = HabitCompletionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Возвращаем выполнения привычек текущего пользователя."""
        return HabitCompletion.objects.filter(habit__user=self.request.user)