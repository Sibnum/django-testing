from http import HTTPStatus

from .auth import (NOTES_ADD_URL, NOTES_HOME_URL, NOTES_LIST_URL,
                   NOTES_SUCCESS_URL, USERS_LOGIN_URL, USERS_LOGOUT_URL,
                   USERS_SIGNUP_URL, BaseTestCase, get_note_delete_url,
                   get_note_detail_url, get_note_edit_url)


class TestRoutes(BaseTestCase):
    """Тестирует пути."""

    def test_redirects_for_anonymous_user(self):
        """Переадресация анонимного пользователя на страницу логина."""
        login_url = USERS_LOGIN_URL
        pages_with_redirect = (
            NOTES_LIST_URL,
            NOTES_ADD_URL,
            NOTES_SUCCESS_URL,
        )
        for url in pages_with_redirect:
            with self.subTest(url=url):
                redirect_url = f'{login_url}?next={url}'
                response = self.anonymous_client.get(url)
                self.assertRedirects(response, redirect_url)

        url_functions = {
            'notes:detail': get_note_detail_url,
            'notes:edit': get_note_edit_url,
            'notes:delete': get_note_delete_url
        }
        pages_with_slug = (
            'notes:detail',
            'notes:edit',
            'notes:delete',
        )
        for name in pages_with_slug:
            with self.subTest(name=name):
                url = url_functions[name](self.note_first_author.slug,)
                redirect_url = f'{login_url}?next={url}'
                response = self.anonymous_client.get(url)
                self.assertRedirects(response, redirect_url)

        pages_for_all = (
            NOTES_HOME_URL,
            USERS_SIGNUP_URL,
            USERS_LOGIN_URL,
        )
        for url in pages_for_all:
            with self.subTest(url=url):
                response = self.anonymous_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

        response = self.anonymous_client.post(USERS_LOGOUT_URL)
        self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_routes_for_auth_users(self):
        """Проверка маршрутов для авторизованных пользователей."""
        pages_for_auth_user = (
            NOTES_LIST_URL,
            NOTES_SUCCESS_URL,
            NOTES_ADD_URL,
        )
        for url in pages_for_auth_user:
            with self.subTest(url=url):
                response = self.first_author_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

        pages_for_all = (
            NOTES_HOME_URL,
            USERS_SIGNUP_URL,
            USERS_LOGIN_URL,
        )
        for url in pages_for_all:
            with self.subTest(url=url):
                response = self.first_author_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

        response = self.first_author_client.post(USERS_LOGOUT_URL)
        self.assertEqual(response.status_code, HTTPStatus.OK)
        users_statuses = (
            (self.first_author, HTTPStatus.OK),
            (self.second_author, HTTPStatus.NOT_FOUND),
        )
        url_functions = {
            'notes:detail': get_note_detail_url,
            'notes:edit': get_note_edit_url,
            'notes:delete': get_note_delete_url
        }
        for user, status in users_statuses:
            self.first_author_client.force_login(user)
            for name in ('notes:detail', 'notes:delete', 'notes:edit'):
                with self.subTest(user=user, name=name):
                    url = url_functions[name](self.note_first_author.slug,)
                    response = self.first_author_client.get(url)
                    self.assertEqual(response.status_code, status)
