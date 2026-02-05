from http import HTTPStatus
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

User = get_user_model()


class TestRoutes(TestCase):
    """Тестирует пути."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт аутентифицированного пользователя."""
        cls.user = User.objects.create(username='auth_user')
        cls.user_client = Client()
        cls.user_client.force_login(cls.user)  # auth_user залогинен в клиенте

    def test_home_page_for_anonymous_user(self):
        """Доступность домашней страницы для анонимного пользователя."""
        url = reverse('notes:home')
        responce = self.client.get(url)
        self.assertEqual(responce.status_code, HTTPStatus.OK)

    def test_notes_page_for_auth_user(self):
        """Доступность страницы notes/ для пользователя."""
        url = reverse('notes:list')
        response = self.user_client.get(url)
        self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_done_page_for_auth_user(self):
        """Доступность страницы done/ для пользователя."""
        url = reverse('notes:success')
        response = self.user_client.get(url)
        self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_add_page_for_auth_user(self):
        """Доступность страницы add/ для пользователя."""
        url = reverse('notes:add')
        response = self.user_client.get(url)
        self.assertEqual(response.status_code, HTTPStatus.OK)
