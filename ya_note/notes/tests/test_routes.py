from http import HTTPStatus

from django.contrib.auth import get_user_model
from django.urls import reverse
from .auth import BaseTestCase

User = get_user_model()


class TestRoutes(BaseTestCase):
    """Тестирует пути."""

    def test_home_page_for_anonymous_user(self):
        """Доступность домашней страницы для анонимного пользователя."""
        url = reverse('notes:home')
        response = self.anonymous_client.get(url)
        self.assertEqual(response.status_code, HTTPStatus.OK)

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
                response = self.first_author_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_availability_for_note_detail_delete_edit(self):
        """Доступность заметки, удаления и редактирования только автору."""
        users_statuses = (
            (self.first_author, HTTPStatus.OK),
            (self.second_author, HTTPStatus.NOT_FOUND),
        )
        for user, status in users_statuses:
            self.first_author_client.force_login(user)
            for name in ('notes:detail', 'notes:delete', 'notes:edit'):
                with self.subTest(user=user, name=name):
                    url = reverse(name, args=(self.note_first_author.slug,))
                    response = self.first_author_client.get(url)
                    self.assertEqual(response.status_code, status)

    def test_redirects_for_anonymous_user(self):
        """Переадресация анонимного пользователя на страницу логина."""
        login_url = reverse('users:login')
        pages_without_slug = (
            'notes:list',
            'notes:add',
            'notes:success',
        )
        for name in pages_without_slug:
            with self.subTest(name=name):
                url = reverse(name)
                redirect_url = f'{login_url}?next={url}'
                response = self.anonymous_client.get(url)
                self.assertRedirects(response, redirect_url)
        pages_with_slug = (
            'notes:detail',
            'notes:edit',
            'notes:delete',
        )
        for name in pages_with_slug:
            with self.subTest(name=name):
                url = reverse(name, args=(self.note_first_author.slug,))
                redirect_url = f'{login_url}?next={url}'
                response = self.anonymous_client.get(url)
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
                response = self.anonymous_client.post(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)
