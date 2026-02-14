from notes.forms import NoteForm

from .auth import (NOTES_ADD_URL, NOTES_LIST_URL, BaseTestCase,
                   get_note_edit_url)


class TestContent(BaseTestCase):
    """Тестирование контента."""

    def test_note_in_object_list(self):
        """Наличие заметки в словаре context."""
        response = self.first_author_client.get(NOTES_LIST_URL)
        object_list = response.context['object_list']
        self.assertIn(self.note_first_author, object_list)
        self.assertNotIn(self.note_second_author, object_list)
        note_from_context = object_list.filter(
            id=self.note_first_author.id
        ).first()
        self.assertEqual(note_from_context.title, self.note_first_author.title)
        self.assertEqual(note_from_context.text, self.note_first_author.text)
        self.assertEqual(note_from_context.slug, self.note_first_author.slug)
        self.assertEqual(
            note_from_context.author, self.note_first_author.author
        )
        self.assertNotIn(self.note_second_author, object_list)

    def test_notes_isolation(self):
        """Изоляция заметок разных авторов."""
        response = self.first_author_client.get(NOTES_LIST_URL)
        object_list = response.context['object_list']
        self.assertIn(self.note_first_author, object_list)
        self.assertNotIn(self.note_second_author, object_list)

        response = self.second_author_client.get(NOTES_LIST_URL)
        object_list = response.context['object_list']
        self.assertIn(self.note_second_author, object_list)
        self.assertNotIn(self.note_first_author, object_list)

    def test_add_and_edit_pages_has_form(self):
        """Наличие формы в страницах добавления и редактирования заметки."""
        urls = (
            NOTES_ADD_URL,
            get_note_edit_url(self.note_first_author.slug)
        )
        for url in urls:
            response = self.first_author_client.get(url)
            self.assertIn('form', response.context)
            self.assertIsInstance(response.context['form'], NoteForm)
