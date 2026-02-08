import pytest

from http import HTTPStatus

from django.urls import reverse
from news.models import Comment

@pytest.mark.django_db
def test_anon_user_cant_create_comment(client, news):
    """Анонимный пользователь не сожет создать комментарий."""
    comment_data = {'text': 'Текст комментария'}
    url = reverse('news:detail', kwargs={'pk': news.pk})
    response = client.post(url, data=comment_data)
    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(reverse('users:login'))
    assert Comment.objects.count() == 0