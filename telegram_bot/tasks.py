import os
import telegram
from celery import shared_task
from django.conf import settings
from django.utils import timezone
from datetime import datetime, timedelta
from habits.models import Habit


@shared_task
def send_daily_reminders():
    """Отправка ежедневных напоминаний о привычках."""

    bot = telegram.Bot(token=settings.TELEGRAM_BOT_TOKEN)
    now = timezone.now()

    # Находим привычки, которые нужно выполнить сегодня
    habits = Habit.objects.filter(
        time__hour=now.hour,
        time__minute=now.minute
    ).select_related('user')

    for habit in habits:
        try:
            # Получаем chat_id пользователя (должен быть сохранен при регистрации)
            if hasattr(habit.user, 'telegram_chat_id') and habit.user.telegram_chat_id:
                message = (
                    f"⏰ Напоминание о привычке!\n\n"
                    f"📍 Место: {habit.place}\n"
                    f"🕐 Время: {habit.time.strftime('%H:%M')}\n"
                    f"📝 Действие: {habit.action}\n"
                    f"⏱️ Время на выполнение: {habit.duration} секунд\n"
                )

                if habit.reward:
                    message += f"🎁 Вознаграждение: {habit.reward}\n"
                elif habit.related_habit:
                    message += f"🎁 Связанная привычка: {habit.related_habit.action}\n"

                bot.send_message(
                    chat_id=habit.user.telegram_chat_id,
                    text=message
                )

                print(f"Отправлено напоминание пользователю {habit.user.username}")

        except Exception as e:
            print(f"Ошибка отправки сообщения: {e}")

    return f"Отправлено {len(habits)} напоминаний"