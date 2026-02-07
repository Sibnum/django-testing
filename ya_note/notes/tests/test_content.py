from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from notes.models import Note

User = get_user_model()


class TestContent(TestCase):
    """Тестирование контента."""

    LIST_URL = reverse('notes:list')

    @classmethod
    def setUpTestData(cls):
        """Создаёт общие данные."""
        cls.author = User.objects.create(username='author')
        cls.user_client = Client()
        cls.user_client.force_login(cls.author)
        # создание заметки
        cls.note = Note.objects.create(
            title='Заметка', text='Текст заметки', author=cls.author
        )
    
    def test_note_in_object_list(self):
        """Наличие заметки в словаре context."""
        # загрузка страницы с заметками
        response = self.user_client.get(self.LIST_URL)
        # список объектов из словаря контекста
        object_list = response.context['object_list']
        self.assertIn(self.note, object_list)
