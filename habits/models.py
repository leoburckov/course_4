from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator

User = get_user_model()


class Habit(models.Model):
    """Модель привычки."""

    PERIOD_CHOICES = [
        ('daily', 'Ежедневно'),
        ('weekly', 'Еженедельно'),
        ('monthly', 'Ежемесячно'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='habits',
        verbose_name='Пользователь'
    )

    # Основные поля
    place = models.CharField(
        max_length=255,
        verbose_name='Место выполнения',
        help_text='Где выполнять привычку'
    )

    time = models.TimeField(
        verbose_name='Время выполнения',
        help_text='Во сколько выполнять привычку'
    )

    action = models.CharField(
        max_length=500,
        verbose_name='Действие',
        help_text='Что делать (максимум 500 символов)'
    )

    # Признаки привычек
    is_pleasant = models.BooleanField(
        default=False,
        verbose_name='Приятная привычка',
        help_text='Является ли привычка приятной'
    )

    related_habit = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='related_to',
        verbose_name='Связанная привычка',
        help_text='Приятная привычка для вознаграждения'
    )

    frequency = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        verbose_name='Периодичность',
        help_text='Повторять каждые N дней (1-7)'
    )

    reward = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='Вознаграждение',
        help_text='Чем себя вознаградить'
    )

    duration = models.PositiveIntegerField(
        validators=[MaxValueValidator(120)],
        verbose_name='Время на выполнение (секунды)',
        help_text='Максимум 120 секунд'
    )

    is_public = models.BooleanField(
        default=False,
        verbose_name='Публичная привычка',
        help_text='Видна другим пользователям'
    )

    # Технические поля
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_completed = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Привычка'
        verbose_name_plural = 'Привычки'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.action}"

    def clean(self):
        """Кастомные валидации."""
        from django.core.exceptions import ValidationError

        # 1. Нельзя одновременно указать и связанную привычку, и вознаграждение
        if self.related_habit and self.reward:
            raise ValidationError(
                'Нельзя указать одновременно и связанную привычку, и вознаграждение.'
            )

        # 2. Связанные привычки должны быть приятными
        if self.related_habit and not self.related_habit.is_pleasant:
            raise ValidationError(
                'Связанная привычка должна быть приятной.'
            )

        # 3. У приятной привычки не может быть вознаграждения или связанной привычки
        if self.is_pleasant:
            if self.reward:
                raise ValidationError(
                    'У приятной привычки не может быть вознаграждения.'
                )
            if self.related_habit:
                raise ValidationError(
                    'У приятной привычки не может быть связанной привычки.'
                )

        # 4. Периодичность не реже 1 раза в 7 дней
        if self.frequency > 7:
            raise ValidationError(
                'Привычку нельзя выполнять реже, чем 1 раз в 7 дней.'
            )

    def save(self, *args, **kwargs):
        """Вызов clean перед сохранением."""
        self.full_clean()
        super().save(*args, **kwargs)


class HabitCompletion(models.Model):
    """Отметка о выполнении привычки."""

    habit = models.ForeignKey(
        Habit,
        on_delete=models.CASCADE,
        related_name='completions',
        verbose_name='Привычка'
    )

    completed_at = models.DateTimeField(auto_now_add=True)
    is_completed = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Выполнение привычки'
        verbose_name_plural = 'Выполнения привычек'
        ordering = ['-completed_at']

    def __str__(self):
        return f"{self.habit} - {self.completed_at}"