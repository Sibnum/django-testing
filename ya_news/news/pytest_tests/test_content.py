from datetime import timedelta

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from news.forms import CommentForm
from news.models import Comment, News

User = get_user_model()


def test_news_count_on_home_page(client):
    """Отображение не более 10 новостей на главной странице."""
    news_list = [
        News(
            title=f'Новость {new_number + 1}',
            text=f'Текст новости {new_number + 1}',
            date=timezone.now().date(),
        )
        for new_number in range(settings.NEWS_COUNT_ON_HOME_PAGE + 1)
    ]
    News.objects.bulk_create(news_list)
    response = client.get(reverse('news:home'))
    news_count = len(response.context['object_list'])
    expected_count = settings.NEWS_COUNT_ON_HOME_PAGE
    assert news_count == expected_count


def test_news_ordering_on_home_page(client):
    """Проверка, что новости отсортированы по дате от новых к старым."""
    today = timezone.now().date()
    news_list = [
        News(
            title=f'Новость {new_number + 1}',
            text=f'Текст новости {new_number + 1}',
            date=today - timedelta(days=new_number),
        )
        for new_number in range(settings.NEWS_COUNT_ON_HOME_PAGE + 1)
    ]
    News.objects.bulk_create(news_list)
    response = client.get(reverse('news:home'))
    news_list = response.context['object_list']
    dates = [news.date for news in news_list]
    assert dates == sorted(dates, reverse=True)


def test_comments_order(client, news):
    """Проверка, что комментарии отсортированы от старых к новым."""
    now = timezone.now()
    authors = []
    for number in range(5):
        author = User.objects.create(username=f'user{number}')
        authors.append(author)
    comments = [
        Comment(
            news=news,
            author=authors[number],
            text=f'Комментарий {number}',
            created=now - timedelta(minutes=5 - number)
        )
        for number in range(5)
    ]
    Comment.objects.bulk_create(comments)
    response = client.get(reverse('news:detail', kwargs={'pk': news.pk}))
    comments = response.context['news'].comment_set.all()
    created_times = [comment.created for comment in comments]
    assert created_times == sorted(created_times)


def test_anon_user_cant_see_comment_form(client, news):
    """Анонимному пользователю недоступна форма для отправки комментария."""
    response = client.get(reverse('news:detail', kwargs={'pk': news.pk}))
    assert 'form' not in response.context


def test_auth_user_can_see_comment_form(author_client, news):
    """Авторизованному пользователю доступна форма для отправки комментария."""
    response = (
        author_client.get(reverse('news:detail', kwargs={'pk': news.pk}))
    )
    assert 'form' in response.context
    assert isinstance(response.context['form'], CommentForm)
