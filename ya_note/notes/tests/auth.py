from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse_lazy
from notes.models import Note

User = get_user_model()

LIST_URL = reverse_lazy('notes:list')
ADD_URL = reverse_lazy('notes:add')
SUCCESS_URL = reverse_lazy('notes:success')
LOGIN_URL = reverse_lazy('users:login')


class BaseTestCase:
    """Базовый класс для тестов с общими настройками."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт общие данные для всех тестов."""
        cls.first_author = User.objects.create(username='first_author')
        cls.second_author = User.objects.create(username='second_author')
        cls.note_first_author = Note.objects.create(
            title='Заметка первого автора',
            text='Текст заметки первого автора',
            author=cls.first_author,
        )
        cls.note_second_author = Note.objects.create(
            title='Заметка второго автора',
            text='Текст заметки второго автора',
            author=cls.second_author,
        )

    def setUp(self):
        """Общая инициализация для всех тестов."""
        self.first_author
