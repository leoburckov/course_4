import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('config')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Планирование задач
app.conf.beat_schedule = {
    'send-daily-reminders': {
        'task': 'telegram_bot.tasks.send_daily_reminders',
        'schedule': crontab(minute='*/10'),  # Каждые 10 минут
    },
    'check-habit-completions': {
        'task': 'habits.tasks.check_habit_completions',
        'schedule': crontab(hour=23, minute=59),  # Ежедневно в 23:59
    },
}
