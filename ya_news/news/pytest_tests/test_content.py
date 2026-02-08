import pytest
from django.conf import settings
from django.urls import reverse
from django.utils import timezone
from news.models import News
from datetime import timedelta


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
