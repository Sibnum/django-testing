from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from notes.forms import NoteForm
from notes.models import Note

from .auth import LIST_URL

User = get_user_model()


class TestContent(TestCase):
    """Тестирование контента."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт авторов и заметки для всех тестов."""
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
        """Создаёт клиенты для разных авторов перед каждым тестом."""
        self.first_author_client = Client()
        self.first_author_client.force_login(self.first_author)
        self.second_author_client = Client()
        self.second_author_client.force_login(self.second_author)

    def test_note_in_object_list(self):
        """Наличие заметки в словаре context."""
        response = self.first_author_client.get(LIST_URL)
        object_list = response.context['object_list']
        self.assertIn(self.note_first_author, object_list)

    def test_notes_isolation(self):
        """Изоляция заметок разных авторов."""
        response = self.first_author_client.get(LIST_URL)
        object_list = response.context['object_list']
        self.assertIn(self.note_first_author, object_list)
        self.assertNotIn(self.note_second_author, object_list)

        response = self.second_author_client.get(LIST_URL)
        object_list = response.context['object_list']
        self.assertIn(self.note_second_author, object_list)
        self.assertNotIn(self.note_first_author, object_list)

    def test_add_and_edit_pages_has_form(self):
        """Наличие формы в страницах добавления и редактирования заметки."""
        urls = (
            reverse('notes:add'),
            reverse('notes:edit', args=(self.note_first_author.slug,))
        )
        for url in urls:
            response = self.first_author_client.get(url)
            self.assertIn('form', response.context)
            self.assertIsInstance(response.context['form'], NoteForm)
