from django.contrib.auth import get_user_model
from django.urls import reverse
from notes.forms import NoteForm

from .auth import BaseTestCase, ADD_URL, LIST_URL, SUCCESS_URL, get_edit_url

User = get_user_model()


class TestContent(BaseTestCase):
    """Тестирование контента."""

    def test_note_in_object_list(self):
        """Наличие заметки в словаре context."""
        response = self.first_author_client.get(LIST_URL)
        object_list = response.context['object_list']
        note_from_context = object_list.get(id=self.note_first_author.id)
        self.assertEqual(note_from_context.title, self.note_first_author.title)
        self.assertEqual(note_from_context.text, self.note_first_author.text)
        self.assertEqual(note_from_context.slug, self.note_first_author.slug)
        self.assertEqual(
            note_from_context.author, self.note_first_author.author
        )
        self.assertNotIn(self.note_second_author, object_list)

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
            ADD_URL,
            get_edit_url(self.note_first_author.slug)
        )
        for url in urls:
            response = self.first_author_client.get(url)
            self.assertIn('form', response.context)
            self.assertIsInstance(response.context['form'], NoteForm)
