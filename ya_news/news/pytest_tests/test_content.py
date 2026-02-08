import pytest
from django.contrib.auth import get_user_model
from django.conf import settings
from django.urls import reverse
from django.utils import timezone

from news.forms import CommentForm
from news.models import News, Comment
from datetime import timedelta

User = get_user_model()


@pytest.mark.django_db
def test_news_count_on_home_page(client):
    """Отображение не более 10 новостей на главной странице."""
    for i in range(settings.NEWS_COUNT_ON_HOME_PAGE + 1):
        News.objects.create(
            title=f'Новость {i + 1}',
            text=f'Текст новости {i + 1}',
            date=timezone.now().date(),
        )
    response = client.get(reverse('news:home'))
    news_count = len(response.context['object_list'])
    expected_count = settings.NEWS_COUNT_ON_HOME_PAGE
    assert news_count == expected_count


@pytest.mark.django_db
def test_news_ordering_on_home_page(client):
    """Проверка, что новости отсортированы по дате от новых к старым."""
    today = timezone.now().date()
    for i in range(settings.NEWS_COUNT_ON_HOME_PAGE + 1):
        News.objects.create(
            title=f'Новость {i + 1}',
            text=f'Текст новости {i + 1}',
            date=today - timedelta(days=i),
        )
    response = client.get(reverse('news:home'))
    news_list = response.context['object_list']
    dates = [news.date for news in news_list]
    assert dates == sorted(dates, reverse=True)


@pytest.mark.django_db
def test_comments_order(client, news):
    """Проверка, что комментарии отсортированы от старых к новым."""
    now = timezone.now()
    authors = []
    for i in range(5):
        author = User.objects.create(username=f'user{i}')
        authors.append(author)
    for i in range(5):
        Comment.objects.create(
            news=news,
            author=authors[i],
            text=f'Комментарий {i}',
            created=now - timedelta(minutes=5 - i)
        )
    response = client.get(reverse('news:detail', kwargs={'pk': news.pk}))
    comments = response.context['news'].comment_set.all()
    created_times = [comment.created for comment in comments]
    assert created_times == sorted(created_times)


@pytest.mark.django_db
def test_anon_user_cant_see_comment_form(client, news):
    """Анонимному пользователю недоступна форма для отправки комментария."""
    response = client.get(reverse('news:detail', kwargs={'pk': news.pk}))
    assert 'form' not in response.context


@pytest.mark.django_db
def test_auth_user_can_see_comment_form(author_client, news):
    """Авторизованному пользователю доступна форма для отправки комментария."""
    response = (
        author_client.get(reverse('news:detail', kwargs={'pk': news.pk}))
    )
    assert 'form' in response.context
    assert isinstance(response.context['form'], CommentForm)
