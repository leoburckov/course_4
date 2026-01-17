from rest_framework import serializers
from .models import Habit, HabitCompletion
from django.core.exceptions import ValidationError


class HabitSerializer(serializers.ModelSerializer):
    """Сериализатор для привычек."""

    class Meta:
        model = Habit
        fields = [
            'id', 'user', 'place', 'time', 'action', 'is_pleasant',
            'related_habit', 'frequency', 'reward', 'duration',
            'is_public', 'created_at', 'updated_at', 'last_completed'
        ]
        read_only_fields = ['user', 'created_at', 'updated_at', 'last_completed']

    def validate(self, data):
        """Кастомные валидации."""
        # Валидации из модели
        if data.get('related_habit') and data.get('reward'):
            raise serializers.ValidationError(
                'Нельзя указать одновременно и связанную привычку, и вознаграждение.'
            )

        if data.get('related_habit') and not data['related_habit'].is_pleasant:
            raise serializers.ValidationError(
                'Связанная привычка должна быть приятной.'
            )

        if data.get('is_pleasant'):
            if data.get('reward'):
                raise serializers.ValidationError(
                    'У приятной привычки не может быть вознаграждения.'
                )
            if data.get('related_habit'):
                raise serializers.ValidationError(
                    'У приятной привычки не может быть связанной привычки.'
                )

        if data.get('frequency', 1) > 7:
            raise serializers.ValidationError(
                'Привычку нельзя выполнять реже, чем 1 раз в 7 дней.'
            )

        return data


class HabitCompletionSerializer(serializers.ModelSerializer):
    """Сериализатор для отметок о выполнении."""

    class Meta:
        model = HabitCompletion
        fields = ['id', 'habit', 'completed_at', 'is_completed']
        read_only_fields = ['completed_at']


class PublicHabitSerializer(serializers.ModelSerializer):
    """Сериализатор для публичных привычек (без пользователя)."""

    class Meta:
        model = Habit
        fields = [
            'id', 'place', 'time', 'action', 'is_pleasant',
            'frequency', 'duration', 'is_public', 'created_at'
        ]