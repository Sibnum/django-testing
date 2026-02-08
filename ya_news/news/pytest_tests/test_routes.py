from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


@pytest.mark.parametrize(
    'name',
    ('news:home', 'users:login', 'users:signup'),
)
@pytest.mark.django_db
def test_pages_availability_for_anon_user(client, name):
    """Cтраницы входа,
    регистрации и домашняя доступны анонимному пользователю.
    """
    url = reverse(name)
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.django_db
def test_logout_page_availability_for_anon_user(client):
    """Страница выхода доступна анонимному пользователю."""
    url = reverse('users:logout')
    response = client.post(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.django_db
def test_new_detail_availability_for_anon_user(client, news):
    """Страница отдельной новости доступна анонимному пользователю."""
    url = reverse('news:detail', kwargs={'pk': news.pk})
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.django_db
def test_comment_edit_availability_for_author(client, news, comment):
    """Страница редактирования комментария доступна только его автору."""
    user = comment.author
    client.force_login(user)
    url = reverse('news:edit', kwargs={'pk': comment.pk})
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.django_db
def test_comment_delete_availability_for_author(client, news, comment):
    """Страница удаления комментария доступна только его автору."""
    user = comment.author
    client.force_login(user)
    url = reverse('news:delete', kwargs={'pk': comment.pk})
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.django_db
def test_comment_edit_redirects_anon_user(client, comment):
    """Анонимный пользователь перенаправляется на страницу авторизации
    при попытке редактирования комментария.
    """
    url = reverse('news:edit', kwargs={'pk': comment.pk})
    response = client.get(url)
    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(reverse('users:login'))


@pytest.mark.django_db
def test_comment_delete_redirects_anon_user(client, comment):
    """Анонимный пользователь перенаправляется на страницу авторизации
    при попытке удаления комментария.
    """
    url = reverse('news:delete', kwargs={'pk': comment.pk})
    response = client.post(url)
    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(reverse('users:login'))


@pytest.mark.django_db
def test_comment_edit_availability_for_other_user(
    client, news, comment, author
):
    """Страница редактирования комментария недоступна другому пользователю."""
    other_user = User.objects.create(username='other_user')
    client.force_login(other_user)
    url = reverse('news:edit', kwargs={'pk': comment.pk})
    response = client.get(url)
    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.django_db
def test_comment_delete_availability_for_other_user(
    client, news, comment, author
):
    """Страница удаления комметария недоступна другому пользователю."""
    other_user = User.objects.create(username='other_user')
    client.force_login(other_user)
    url = reverse('news:delete', kwargs={'pk': comment.pk})
    response = client.get(url)
    assert response.status_code == HTTPStatus.NOT_FOUND
