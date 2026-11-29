import pytest
from django.core.cache import cache
from rest_framework.test import APIClient


@pytest.fixture(autouse=True)
def clear_cache():
    # ліміт запитів зберігається в кеші, тому очищаємо між тестами
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def telegram_calls(monkeypatch):
    # не ходимо в реальний Telegram, лише записуємо виклики
    calls = []
    monkeypatch.setattr(
        "appointments.signals.notify_new_appointment", lambda a: calls.append(a)
    )
    return calls