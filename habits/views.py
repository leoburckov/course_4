from rest_framework import viewsets, generics, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend

from .models import Habit, HabitCompletion
from .serializers import HabitSerializer, HabitCompletionSerializer, PublicHabitSerializer
from .permissions import IsOwnerOrPublicReadOnly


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
    filterset_fields = ['is_pleasant', 'is_public']

    def get_queryset(self):
        """Возвращаем привычки текущего пользователя."""
        return Habit.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """При создании назначаем текущего пользователя."""
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Отметить привычку как выполненную."""
        habit = self.get_object()

        from django.utils import timezone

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

        completion = HabitCompletion.objects.create(
            habit=habit,
            is_completed=True
        )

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
