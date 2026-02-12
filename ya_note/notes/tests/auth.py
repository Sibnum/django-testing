from django.urls import reverse_lazy

LIST_URL = reverse_lazy('notes:list')
ADD_URL = reverse_lazy('notes:add')
SUCCESS_URL = reverse_lazy('notes:success')
LOGIN_URL = reverse_lazy('users:login')


class BaseTestCase:
    """Базовый класс для тестов с общими настройками."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт общие данные для всех тестов."""
        pass

    def setUp(self):
        """Общая инициализация для всех тестов."""
        pass
