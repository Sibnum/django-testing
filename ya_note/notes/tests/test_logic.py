from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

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
            'slug': 'new-note',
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

    def test_cannot_create_notes_with_same_slug(self):
        """Невозможность создания двух заметок с одинаковым slug."""
        note_data_1 = {
            'title': 'Первая заметка',
            'text': 'Текст первой заметки',
            'slug': 'same-slug',
        }
        response = self.first_author_client.post(
            reverse('notes:add'), data=note_data_1
        )
        self.assertEqual(Note.objects.filter(slug='same-slug').count(), 1)

        note_data_2 = {
            'title': 'Вторая заметка',
            'text': 'Текст второй заметки',
            'slug': 'same-slug',
        }
        response = self.second_author_client.post(
            reverse('notes:add'), data=note_data_2
        )
        self.assertEqual(Note.objects.filter(slug='same-slug').count(), 1)
        form = response.context['form']
        self.assertIn('slug', form.errors)
        self.assertEqual(
            form.errors['slug'],
            (['same-slug - такой slug уже существует, '
             'придумайте уникальное значение!'])
        )

    def test_auto_generate_slug(self):
        """Автоматическая генерация slug, если не указан."""
        note_data = {
            'title': 'Новая заметка без слага',
            'text': 'Текст новой заметки без слага',
        }
        response = self.first_author_client.post(
            reverse('notes:add'), data=note_data
        )
        self.assertRedirects(response, reverse('notes:success'))
        self.assertEqual(
            Note.objects.filter(title='Новая заметка без слага').count(), 1
        )

        note = Note.objects.get(title='Новая заметка без слага')
        expected_slug = 'novaya-zametka-bez-slaga'
        self.assertEqual(note.slug, expected_slug)
        self.assertTrue(note.slug)

    def test_author_can_edit_own_note(self):
        """Автор может редактировать свою заметку."""
        note = self.note_first_author
        url = reverse('notes:edit', args=(note.slug,))
        new_data = {
            'title': 'Обновлённая заметка',
            'text': 'Обновлённый текст заметки',
            'slug': note.slug,
        }
        response = self.first_author_client.post(url, data=new_data)
        self.assertRedirects(response, reverse('notes:success'))

        note.refresh_from_db()
        self.assertEqual(note.title, 'Обновлённая заметка')
        self.assertEqual(note.text, 'Обновлённый текст заметки')

    def test_user_cannot_edit_other_users_note(self):
        """Пользователь не может редактировать чужие заметки."""
        note = self.note_first_author
        url = reverse('notes:edit', args=(note.slug,))
        new_data = {
            'title': 'Взломанная заметка',
            'text': 'Взломанный текст',
            'slug': note.slug,
        }
        response = self.second_author_client.post(url, data=new_data)
        self.assertEqual(response.status_code, 404)

        note.refresh_from_db()
        self.assertNotEqual(note.title, 'Взломанная заметка')
        self.assertNotEqual(note.text, 'Взломанный текст')

    def test_author_can_delete_own_note(self):
        """Автор может удалить свою заметку."""
        note = self.note_first_author
        url = reverse('notes:delete', args=(note.slug,))
        response = self.first_author_client.post(url)
        self.assertRedirects(response, reverse('notes:success'))

    def test_user_cannot_delete_other_users_note(self):
        """Пользователь не может удалить чужие заметки."""
        note = self.note_first_author
        url = reverse('notes:delete', args=(note.slug,))
        response = self.second_author_client.post(url)
        self.assertEqual(response.status_code, 404)
