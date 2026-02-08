import pytest
from news.models import News


@pytest.fixture
def news():
    """Создаёт тестовую новость."""
    return News.objects.create(
        title='Тестовая новость',
        text='Текст тестовой новости',
    )