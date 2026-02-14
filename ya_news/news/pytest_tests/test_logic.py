from http import HTTPStatus

import pytest
from pytest_django.asserts import assertRedirects
from pytest_lazyfixture import lazy_fixture as lf

from django.contrib.auth import get_user_model
from news.models import Comment

User = get_user_model()


def test_anon_user_cant_create_comment(client, detail_url, login_url):
    """Анонимный пользователь не может создать комментарий."""
    comment_data = {'text': 'Текст комментария'}
    url = detail_url
    start_count = Comment.objects.count()
    response = client.post(url, data=comment_data)
    expected_url = f'{login_url}?next={url}'
    assertRedirects(response, expected_url)
    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(login_url)
    assert Comment.objects.count() == start_count


def test_auth_user_can_create_comment(author_client, news, author, detail_url):
    """Авторизованный пользователь может создать комментарий."""
    old_comment_pks = set(Comment.objects.values_list('pk', flat=True))
    comment_data = {'text': 'Текст комментария'}
    url = detail_url
    response = author_client.post(url, data=comment_data)
    assert response.status_code == HTTPStatus.FOUND

    new_comment_pks = set(Comment.objects.values_list('pk', flat=True))
    created_pks = new_comment_pks - old_comment_pks
    assert len(created_pks) == 1

    comment = Comment.objects.exclude(pk__in=old_comment_pks).get()
    assert comment.text == comment_data['text']
    assert comment.news == news
    assert comment.author == author


def test_comment_with_bad_word_by_auth_user(author_client, detail_url):
    """Проверка запрещённых слов.

    Авторизованный пользователь не может создать комментарий
    с запрещенным словом.
    """
    comment_data = {'text': 'Текст комментария с редиска'}
    url = detail_url
    start_count = Comment.objects.count()
    response = author_client.post(url, data=comment_data)
    assert response.status_code == HTTPStatus.OK
    assert Comment.objects.count() == start_count
    assert 'form' in response.context
    assert response.context['form'].errors


def test_comment_edit_with_bad_word_by_author(
        author_client, comment, edit_url
):
    """Редактирование комментария запрещённым словом.

    Автор не может отредактировать комментарий, добавив запрещенное слово.
    """
    comment_data = {'text': 'Текст комментария с редиска'}
    url = edit_url
    start_count = Comment.objects.count()
    response = author_client.post(url, data=comment_data)
    assert response.status_code == HTTPStatus.OK
    assert Comment.objects.count() == start_count
    update_comment = Comment.objects.get(pk=comment.pk)
    assert update_comment.text != comment_data['text']
    assert 'form' in response.context
    assert response.context['form'].errors


@pytest.mark.parametrize(
    'url, expected_status',
    (
        (lf('edit_url'), HTTPStatus.FOUND),
        (lf('delete_url'), HTTPStatus.FOUND),
    )
)
def test_author_can_edit_and_delete_own_comment(
    url, expected_status, author_client, comment, edit_url
):
    """Автор может отредактировать или удалить свой комментарий."""
    if url == edit_url:
        new_text = 'Обновлённый текст комментария'
        response = author_client.post(url, {'text': new_text})
        assert response.status_code == expected_status
        update_comment = Comment.objects.get(pk=comment.pk)
        assert update_comment.text == new_text
    else:
        response = author_client.post(url)
        assert response.status_code == expected_status
        assert Comment.objects.count() == 0


def test_user_cant_edit_comment_of_another_user(
        client, comment, edit_url, assert_comment_unchanged
):
    """Пользователь не может редактировать чужой комментарий."""
    original_comment = Comment.objects.get(pk=comment.pk)
    another_user = User.objects.create(username='another_user')
    client.force_login(another_user)
    new_text = 'Обновлённый текст комментария'
    url = edit_url
    response = client.post(url, {'text': new_text})
    assert response.status_code == HTTPStatus.NOT_FOUND
    update_comment = Comment.objects.get(pk=comment.pk)
    assert update_comment.text != new_text
    assert_comment_unchanged(original_comment, update_comment)


def test_user_cant_delete_comment_of_another_user(
        client, delete_url, comment, assert_comment_unchanged
):
    """Пользователь не может удалить чужой комментарий."""
    original_comment = Comment.objects.get(pk=comment.pk)
    another_user = User.objects.create(username='another_user')
    client.force_login(another_user)
    url = delete_url
    response = client.post(url)
    assert response.status_code == HTTPStatus.NOT_FOUND
    assert Comment.objects.count() == 1

    unchanged_comment = Comment.objects.get(pk=comment.pk)
    assert_comment_unchanged(original_comment, unchanged_comment)
