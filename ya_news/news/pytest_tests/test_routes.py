import pytest
from http import HTTPStatus

from django.urls import reverse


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