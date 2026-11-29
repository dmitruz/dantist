import pytest

from appointments.models import Appointment

URL = "/api/appointments/"
VALID = {
    "first_name": "Тест",
    "last_name": "Тестовий",
    "phone": "+380682082678",
    "email": "test@example.com",
}

pytestmark = pytest.mark.django_db


def test_creates_appointment(client, telegram_calls):
    r = client.post(URL, VALID, format="json")
    assert r.status_code == 201
    assert Appointment.objects.count() == 1


def test_rejects_invalid_phone(client, telegram_calls):
    r = client.post(URL, {**VALID, "phone": "abc"}, format="json")
    assert r.status_code == 400
    assert Appointment.objects.count() == 0


def test_rejects_missing_fields(client, telegram_calls):
    r = client.post(URL, {"first_name": "Тест"}, format="json")
    assert r.status_code == 400


def test_telegram_notified_on_create(client, telegram_calls, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        client.post(URL, VALID, format="json")
    assert len(telegram_calls) == 1


def test_no_telegram_when_invalid(client, telegram_calls, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        client.post(URL, {**VALID, "phone": "abc"}, format="json")
    assert telegram_calls == []


def test_rate_limit_blocks_21st_request(client, telegram_calls):
    codes = [client.post(URL, VALID, format="json").status_code for _ in range(21)]
    assert codes[:20] == [201] * 20
    assert codes[20] == 429