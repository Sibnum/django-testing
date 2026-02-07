from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from notes.models import Note

User = get_user_model()


from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from notes.forms import NoteForm
from notes.models import Note

User = get_user_model()


class TestLogic(TestCase):
    """Тестирование логики."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт авторов и заметки для всех тестов."""
        # создание авторов
        cls.first_author = User.objects.create(username='first_author')
        cls.second_author = User.objects.create(username='second_author')
        # создание заметок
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
        cls.url = reverse('notes:add')

    def setUp(self):
        """Создаёт клиенты для разных авторов перед каждым тестом."""
        self.anonymous_client = Client()
        self.first_author_client = Client()
        self.first_author_client.force_login(self.first_author)
        self.second_author_client = Client()
        self.second_author_client.force_login(self.second_author)

    def test_auth_author_can_create_note(self):
        """Возможность создания заметки
        аутентифицированным автором и анонимным.
        """
        note_data = {
            'title': 'Новая заметка',
            'text': 'Текст новой заметки',
            'slug': 'new-note'
        }
        response = self.anonymous_client.post(self.url, data=note_data)
        login_url = reverse('users:login')
        self.assertRedirects(response, f'{login_url}?next={self.url}')
        self.assertEqual(Note.objects.filter(slug='new-note').count(), 0)

        response = self.first_author_client.post(self.url, data=note_data)
        success_url = reverse('notes:success')
        self.assertRedirects(response, success_url)
        self.assertEqual(Note.objects.filter(slug='new-note').count(), 1)

        note = Note.objects.get(slug='new-note')
        self.assertEqual(note.author, self.first_author)
        self.assertEqual(note.title, 'Новая заметка')
        self.assertEqual(note.text, 'Текст новой заметки')
