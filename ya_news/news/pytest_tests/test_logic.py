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


@pytest.mark.django_db
def test_auth_user_can_create_comment(author_client, news, author):
    """Авторизованный пользователь может создать комментарий."""
    comment_data = {'text': 'Текст комментария'}
    url = reverse('news:detail', kwargs={'pk': news.pk})
    response = author_client.post(url, data=comment_data)
    assert response.status_code == HTTPStatus.FOUND
    assert Comment.objects.count() == 1
    comment = Comment.objects.get()
    assert comment.text == comment_data['text']
    assert comment.news == news
    assert comment.author == author


@pytest.mark.django_db
def test_comment_with_bad_word_by_auth_user(author_client, news):
    """Авторизованный пользователь не может создать комментарий
    с запрещенным словом.
    """
    comment_data = {'text': 'Текст комментария с редиска'}
    url = reverse('news:detail', kwargs={'pk': news.pk})
    response = author_client.post(url, data=comment_data)
    assert response.status_code == 200
    assert Comment.objects.count() == 0
    assert 'form' in response.context
    assert response.context['form'].errors


@pytest.mark.django_db
def test_comment_edit_with_bad_word_by_author(author_client, comment, author):
    """Автор не может отредактировать комментарий,
    добавив запрещенное слово.
    """
    comment_data = {'text': 'Текст комментария с редиска'}
    url = reverse('news:edit', kwargs={'pk': comment.pk})
    response = author_client.post(url, data=comment_data)
    assert response.status_code == 200
    comment.refresh_from_db()
    assert comment.text != comment_data['text']
    assert 'form' in response.context
    assert response.context['form'].errors