from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from news.models import News, Comment

User = get_user_model()


@pytest.mark.parametrize(
    'url_fixture',
    ('home_url', 'login_url', 'signup_url'),
)
def test_pages_availability_for_anon_user(client, url_fixture, request):
    """Доступность страниц анонимному пользователю.

    Cтраницы входа, регистрации и домашняя доступны анонимному пользователю.
    """
    url = request.getfixturevalue(url_fixture)
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


def test_logout_page_availability_for_anon_user(client, logout_url):
    """Страница выхода доступна анонимному пользователю."""
    news_count_before = News.objects.count()
    comment_count_before = Comment.objects.count()
    user_count_before = User.objects.count()
    url = logout_url
    response = client.post(url)

    assert News.objects.count() == news_count_before
    assert Comment.objects.count() == comment_count_before
    assert User.objects.count() == user_count_before
    assert response.status_code == HTTPStatus.OK


def test_new_detail_availability_for_anon_user(client, detail_url):
    """Страница отдельной новости доступна анонимному пользователю."""
    url = detail_url
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


def test_comment_edit_availability_for_author(client, edit_url, comment):
    """Страница редактирования комментария доступна только его автору."""
    user = comment.author
    client.force_login(user)
    url = edit_url
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


def test_comment_delete_availability_for_author(client, delete_url, comment):
    """Страница удаления комментария доступна только его автору."""
    user = comment.author
    client.force_login(user)
    url = delete_url
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


def test_comment_edit_redirects_anon_user(client, edit_url, login_url):
    """Анонимный пользователь перенаправляется на страницу авторизации
    при попытке редактирования комментария.
    """
    url = edit_url
    response = client.get(url)
    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(login_url)


def test_comment_delete_redirects_anon_user(client, delete_url, login_url):
    """Анонимный пользователь перенаправляется на страницу авторизации
    при попытке удаления комментария.
    """
    url = delete_url
    response = client.post(url)
    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(login_url)


def test_comment_edit_availability_for_other_user(client, edit_url):
    """Страница редактирования комментария недоступна другому пользователю."""
    other_user = User.objects.create(username='other_user')
    client.force_login(other_user)
    url = edit_url
    response = client.get(url)
    assert response.status_code == HTTPStatus.NOT_FOUND


def test_comment_delete_availability_for_other_user(client, delete_url):
    """Страница удаления комметария недоступна другому пользователю."""
    other_user = User.objects.create(username='other_user')
    client.force_login(other_user)
    url = delete_url
    response = client.get(url)
    assert response.status_code == HTTPStatus.NOT_FOUND
