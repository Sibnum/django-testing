from http import HTTPStatus

from notes.models import Note

from .auth import (NOTES_ADD_URL, NOTES_SUCCESS_URL, USERS_LOGIN_URL,
                   BaseTestCase, get_note_delete_url, get_note_edit_url)


class TestLogic(BaseTestCase):
    """Тестирование логики."""

    def test_auth_author_can_create_note(self):
        """Тестирование заметки.

        Возможность создания заметки аутентифицированным автором и анонимным.
        """
        note_data = {
            'title': 'Новая заметка',
            'text': 'Текст новой заметки',
            'slug': 'new-note',
        }
        self.assertEqual(Note.objects.filter(slug='new-note').count(), 0)
        notes_count_before = Note.objects.count()
        response = self.anonymous_client.post(NOTES_ADD_URL, data=note_data)
        login_url = USERS_LOGIN_URL
        self.assertRedirects(response, f'{login_url}?next={NOTES_ADD_URL}')
        self.assertEqual(Note.objects.count(), notes_count_before)
        self.assertEqual(Note.objects.filter(slug='new-note').count(), 0)

        response = self.first_author_client.post(NOTES_ADD_URL, data=note_data)
        success_url = NOTES_SUCCESS_URL
        self.assertRedirects(response, success_url)

        self.assertEqual(Note.objects.count(), notes_count_before + 1)
        self.assertEqual(Note.objects.filter(slug='new-note').count(), 1)

        note = Note.objects.get(slug='new-note')
        self.assertEqual(note.author, self.first_author)
        self.assertEqual(note.title, note_data['title'])
        self.assertEqual(note.text, note_data['text'])

    def test_cannot_create_notes_with_same_slug(self):
        """Невозможность создания двух заметок с одинаковым slug."""
        note_data_1 = {
            'title': 'Первая заметка',
            'text': 'Текст первой заметки',
            'slug': 'same-slug',
            'author': self.first_author,
        }
        Note.objects.create(**note_data_1)
        self.assertEqual(Note.objects.filter(slug='same-slug').count(), 1)

        note_data_2 = {
            'title': 'Вторая заметка',
            'text': 'Текст второй заметки',
            'slug': 'same-slug',
        }
        response = self.second_author_client.post(
            NOTES_ADD_URL, data=note_data_2
        )
        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertEqual(Note.objects.filter(slug='same-slug').count(), 1)
        form = response.context['form']
        self.assertIn('slug', form.errors)
        self.assertEqual(
            tuple(form.errors['slug']),
            ('same-slug - такой slug уже существует, '
             'придумайте уникальное значение!',)
        )

    def test_auto_generate_slug(self):
        """Автоматическая генерация slug, если не указан."""
        note_data = {
            'title': 'Новая заметка без слага',
            'text': 'Текст новой заметки без слага',
        }
        response = self.first_author_client.post(
            NOTES_ADD_URL, data=note_data
        )
        self.assertRedirects(response, NOTES_SUCCESS_URL)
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
        note_pk = note.pk
        url = get_note_edit_url(note.slug)
        new_data = {
            'title': 'Обновлённая заметка',
            'text': 'Обновлённый текст заметки',
            'slug': note.slug,
        }
        response = self.first_author_client.post(url, data=new_data)
        self.assertRedirects(response, NOTES_SUCCESS_URL)
        updated_note = Note.objects.get(pk=note_pk)
        self.assertEqual(updated_note.title, new_data['title'])
        self.assertEqual(updated_note.text, new_data['text'])

    def test_user_cannot_edit_other_users_note(self):
        """Пользователь не может редактировать чужие заметки."""
        note = self.note_first_author
        original_title = note.title
        original_text = note.text
        original_slug = note.slug
        url = get_note_edit_url(note.slug)
        new_data = {
            'title': 'Взломанная заметка',
            'text': 'Взломанный текст',
            'slug': note.slug,
        }
        response = self.second_author_client.post(url, data=new_data)
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        self.assertEqual(note.title, original_title)
        self.assertEqual(note.text, original_text)
        self.assertEqual(note.slug, original_slug)

    def test_author_can_delete_own_note(self):
        """Автор может удалить свою заметку."""
        note = self.note_first_author
        url = get_note_delete_url(note.slug)
        response = self.first_author_client.post(url)
        self.assertRedirects(response, NOTES_SUCCESS_URL)

    def test_user_cannot_delete_other_users_note(self):
        """Пользователь не может удалить чужие заметки."""
        note = self.note_first_author
        url = get_note_delete_url(note.slug)
        response = self.second_author_client.post(url)
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
