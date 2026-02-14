import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

from news.models import Comment, News

User = get_user_model()


def _check(before_comment, after_comment):
    """Вспомогательная функция для assert_comment_unchanged."""
    assert before_comment.news == after_comment.news
    assert before_comment.author == after_comment.author
    assert before_comment.text == after_comment.text
    assert before_comment.created == after_comment.created


@pytest.fixture(autouse=True)
def enable_db_access(db):
    """Включает доступ к БД для всех тестов."""


@pytest.fixture
def home_url():
    """Домашняя страница."""
    return reverse('news:home')


@pytest.fixture
def detail_url(news):
    """Страница отдельной новости."""
    return reverse('news:detail', kwargs={'pk': news.pk})


@pytest.fixture
def edit_url(comment):
    """Страница изменения новости."""
    return reverse('news:edit', kwargs={'pk': comment.pk})


@pytest.fixture
def delete_url(comment):
    """Страница удаления новости."""
    return reverse('news:delete', kwargs={'pk': comment.pk})


@pytest.fixture
def login_url():
    """Страница входа пользователя."""
    return reverse('users:login')


@pytest.fixture
def logout_url():
    """Страница выхода пользователя."""
    return reverse('users:logout')


@pytest.fixture
def signup_url():
    """Страница регистрации пользователя."""
    return reverse('users:signup')


@pytest.fixture
def news():
    """Создаёт тестовую новость."""
    return News.objects.create(
        title='Тестовая новость',
        text='Текст тестовой новости',
    )


@pytest.fixture
def author():
    """Создаёт тестового пользователя-автора."""
    return User.objects.create(username='testuser')


@pytest.fixture
def comment(news, author):
    """Создаёт тестовый комментарий."""
    return Comment.objects.create(
        news=news,
        author=author,
        text='Текст тестового комментария',
    )


@pytest.fixture
def author_client(author):
    """Создаёт клиент для тестового авторизованного пользователя."""
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def anon_client():
    """Создаёт клиент для тестового анонимного пользователя."""
    return Client()


@pytest.fixture
def assert_comment_unchanged():
    """Проверяет неизменность комментария."""
    return _check


@pytest.fixture
def before_comment(comment):
    """Сохраняет состояние комментария до изменений."""
    return comment


@pytest.fixture
def after_comment(comment):
    """Сохраняет состояние комментария после изменений."""
    return comment


@pytest.fixture
def other_user():
    """Другой пользователь."""
    return User.objects.create(username='other_user')


@pytest.fixture
def other_client(other_user):
    """Клиент для другого пользователя."""
    client = Client()
    client.force_login(other_user)
    return client
