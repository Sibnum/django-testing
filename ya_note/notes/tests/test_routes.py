from http import HTTPStatus

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from notes.models import Note

User = get_user_model()


class TestRoutes(TestCase):
    """Тестирует пути."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт общие статические данные."""
        # залогиненный пользователь auth_user
        cls.user = User.objects.create(username='auth_user')
        cls.user_client = Client()
        cls.user_client.force_login(cls.user)
        # автор заметки
        cls.author = User.objects.create(username='author')
        #  заметка
        cls.note = Note.objects.create(
            title='Заметка', text='Текст заметки', author=cls.author
        )

    def test_home_page_for_anonymous_user(self):
        """Доступность домашней страницы для анонимного пользователя."""
        url = reverse('notes:home')
        responce = self.client.get(url)
        self.assertEqual(responce.status_code, HTTPStatus.OK)

    def test_pages_for_auth_user(self):
        """Доступность страниц для пользователя."""
        urls = (
            ('notes:list'),
            ('notes:success'),
            ('notes:add'),
        )
        for name in urls:
            with self.subTest(name=name):
                url = reverse(name)
                response = self.user_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_availability_for_note_detail_delete_edit(self):
        """Доступность заметки, удаления и редактирования только автору."""
        users_statuses = (
            (self.author, HTTPStatus.OK),
            (self.user, HTTPStatus.NOT_FOUND),
        )
        for user, status in users_statuses:
            self.client.force_login(user)
            for name in ('notes:detail', 'notes:delete', 'notes:edit'):
                with self.subTest(user=user, name=name):
                    url = reverse(name, args=(self.note.slug,))
                    response = self.client.get(url)
                    self.assertEqual(response.status_code, status)

    def test_redirects_for_anonymous_user(self):
        """Переадресация анонимного пользователя на страницу логина."""
        login_url = reverse('users:login')
        #  страницы без slug
        pages_without_slug = (
            'notes:list',
            'notes:add',
            'notes:success',
        )
        for name in pages_without_slug:
            with self.subTest(name=name):
                url = reverse(name)
                #  адрес перенаправления
                redirect_url = f'{login_url}?next={url}'
                response = self.client.get(url)
                self.assertRedirects(response, redirect_url)
        #  страницы с slug
        pages_with_slug = (
            'notes:detail',
            'notes:edit',
            'notes:delete',
        )
        for name in pages_with_slug:
            with self.subTest(name=name):
                url = reverse(name, args=(self.note.slug,))
                #  адрес перенаправления
                redirect_url = f'{login_url}?next={url}'
                response = self.client.get(url)
                self.assertRedirects(response, redirect_url)

    def test_pages_for_all_users(self):
        """Доступность страниц регистрации, входа и выхода для всех."""
        urls = (
            ('users:signup'),
            ('users:login'),
            ('users:logout'),
        )
        for name in urls:
            with self.subTest(name=name):
                url = reverse(name)
                response = self.client.post(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)
