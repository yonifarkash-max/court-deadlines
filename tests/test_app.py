import pytest
from datetime import date


@pytest.fixture
def client():
    from app import app
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_get_returns_form(client):
    resp = client.get("/")
    assert resp.status_code == 200
    body = resp.data.decode("utf-8")
    assert "תאריך המצאה" in body


def test_post_calendar_mode_returns_result(client):
    resp = client.post("/", data={
        "start_date": "2026-05-27",
        "days": "3",
        "count_type": "calendar",
    })
    assert resp.status_code == 200
    body = resp.data.decode("utf-8")
    # deadline = May 27 + 3 = May 30 (Sat) → May 31 (Sun)
    assert "31" in body


def test_post_business_mode_returns_result(client):
    resp = client.post("/", data={
        "start_date": "2026-05-28",
        "days": "2",
        "count_type": "business",
    })
    assert resp.status_code == 200


def test_post_empty_date_shows_error(client):
    resp = client.post("/", data={"start_date": "", "days": "10", "count_type": "calendar"})
    body = resp.data.decode("utf-8")
    assert "שגיאה" in body or "נא" in body


def test_post_zero_days_shows_error(client):
    resp = client.post("/", data={"start_date": "2026-05-27", "days": "0", "count_type": "calendar"})
    body = resp.data.decode("utf-8")
    assert "שגיאה" in body or "לפחות" in body


def test_post_invalid_date_shows_error(client):
    resp = client.post("/", data={"start_date": "not-a-date", "days": "10", "count_type": "calendar"})
    body = resp.data.decode("utf-8")
    assert "שגיאה" in body
