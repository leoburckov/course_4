from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from .models import Habit

User = get_user_model()


class HabitModelTest(TestCase):
    """Тесты модели Habit."""

    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )

    def test_create_habit(self):
        """Тест создания привычки."""
        habit = Habit.objects.create(
            user=self.user,
            place='Дома',
            time='08:00:00',
            action='Пить воду',
            duration=30,
            frequency=1
        )
        self.assertEqual(str(habit), f"{self.user.username}: Пить воду")

    def test_habit_validations(self):
        """Тест валидаций привычки."""
        # Тест на длительность > 120 секунд
        with self.assertRaises(Exception):
            Habit.objects.create(
                user=self.user,
                place='Дома',
                time='08:00:00',
                action='Тест',
                duration=130,
                frequency=1
            )


class HabitAPITest(APITestCase):
    """Тесты API привычек."""

    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.habit_data = {
            'place': 'Дома',
            'time': '08:00:00',
            'action': 'Пить воду',
            'duration': 30,
            'frequency': 1,
            'is_public': False
        }

    def test_create_habit(self):
        """Тест создания привычки через API."""
        response = self.client.post('/api/habits/', self.habit_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_list_habits(self):
        """Тест получения списка привычек."""
        Habit.objects.create(user=self.user, **self.habit_data)
        response = self.client.get('/api/habits/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_public_habits(self):
        """Тест получения публичных привычек."""
        # Создаем публичную привычку
        Habit.objects.create(
            user=self.user,
            place='Парк',
            time='09:00:00',
            action='Бегать',
            duration=60,
            frequency=1,
            is_public=True
        )

        # Тестируем без авторизации
        self.client.force_authenticate(user=None)
        response = self.client.get('/api/habits/public/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_complete_habit(self):
        """Тест отметки выполнения привычки."""
        habit = Habit.objects.create(user=self.user, **self.habit_data)
        response = self.client.post(f'/api/habits/{habit.id}/complete/')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

