from http import HTTPStatus
from django.test import TestCase
from django.urls import reverse


class TestRoutes(TestCase):
    """Тестирует пути."""

    def test_home_page(self):
        """Доступность домашней страницы."""
        url = reverse('notes:home')
        responce = self.client.get(url)
        self.assertEqual(responce.status_code, HTTPStatus.OK)
