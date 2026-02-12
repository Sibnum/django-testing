from http import HTTPStatus

import pytest
from pytest_django.asserts import assertRedirects
from pytest_lazyfixture import lazy_fixture as lf


@pytest.mark.parametrize(
    'url, client, expected_status',
    [
        (lf('home_url'), lf('anon_client'), HTTPStatus.OK),
        (lf('login_url'), lf('anon_client'), HTTPStatus.OK),
        (lf('signup_url'), lf('anon_client'), HTTPStatus.OK),
        (lf('logout_url'), lf('anon_client'), HTTPStatus.OK),
        (lf('detail_url'), lf('anon_client'), HTTPStatus.OK),
        (lf('edit_url'), lf('author_client'), HTTPStatus.OK),
        (lf('delete_url'), lf('author_client'), HTTPStatus.OK),
    ]
)
def test_pages_availability(url, client, expected_status, logout_url):
    """Доступность страниц для разных пользователей."""
    if url == logout_url:
        response = client.post(url)
    else:
        response = client.get(url)
    assert response.status_code == expected_status


@pytest.mark.parametrize(
    'url',
    [
        lf('edit_url'),
        lf('delete_url'),
    ]
)
def test_pages_redirect_for_anon_user(url, client, login_url):
    """Переадресация анонимного пользователя на страницу авторизации."""
    expected_url = f'{login_url}?next={url}'
    response = client.get(url)
    assertRedirects(response, expected_url)
