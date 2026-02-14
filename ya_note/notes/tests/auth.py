from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse_lazy

from notes.models import Note

User = get_user_model()

# URL-пути для заметок
NOTES_HOME_URL = reverse_lazy('notes:home')
NOTES_LIST_URL = reverse_lazy('notes:list')
NOTES_ADD_URL = reverse_lazy('notes:add')
NOTES_SUCCESS_URL = reverse_lazy('notes:success')

# URL-пути для пользователей
USERS_SIGNUP_URL = reverse_lazy('users:signup')
USERS_LOGIN_URL = reverse_lazy('users:login')
USERS_LOGOUT_URL = reverse_lazy('users:logout')


def get_note_detail_url(slug):
    """Возвращает URL для просмотра деталей заметки."""
    return reverse_lazy('notes:detail', args=(slug,))


def get_note_edit_url(slug):
    """Возвращает URL для редактирования заметки."""
    return reverse_lazy('notes:edit', args=(slug,))


def get_note_delete_url(slug):
    """Возвращает URL для удаления заметки."""
    return reverse_lazy('notes:delete', args=(slug,))


class BaseTestCase(TestCase):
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
        self.first_author_client = Client()
        self.first_author_client.force_login(self.first_author)
        self.second_author_client = Client()
        self.second_author_client.force_login(self.second_author)
        self.anonymous_client = Client()
