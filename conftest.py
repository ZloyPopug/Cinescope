import pytest
import requests
from constants import BASE_URL, HEADERS
from faker import Faker
faker = Faker()

@pytest.fixture(scope="session")
def auth_session():
    session = requests.Session()
    session.headers.update(HEADERS)

    response = requests.post(
        f"{BASE_URL}/auth",
        headers=HEADERS,
        json={"username": "admin", "password": "password123"}
    )
    assert response.status_code == 200, "Ошибка авторизации"
    token = response.json().get("token")
    assert token is not None, "В ответе не оказалось токена"

    session.headers.update({"Cookie": f"token={token}"})
    return session

@pytest.fixture
def booking_data():
    return {
        "firstname": faker.first_name(),
        "lastname": faker.last_name(),
        "totalprice": faker.random_int(min=100, max=100000),
        "depositpaid": True,
        "bookingdates": {
            "checkin": "2024-04-05",
            "checkout": "2024-04-08"
        },
        "additionalneeds": "Cigars"
    }

@pytest.fixture
def update_booking_data():
    return {
        "firstname": faker.first_name(),
        "lastname": faker.last_name(),
        "totalprice": faker.random_int(min=100, max=100000),
        "depositpaid": True,
        "bookingdates": {
            "checkin": "2024-04-05",
            "checkout": "2024-04-08"
        },
        "additionalneeds": "Cigars"
    }

@pytest.fixture
def patrial_update_booking_data():
    return {
        "firstname": faker.first_name(),
        "depositpaid": True,
        "bookingdates": {
            "checkin": "2024-04-05",
            "checkout": "2024-04-08"
        },
        "additionalneeds": "Cigars"
    }

@pytest.fixture
def negative_not_complete_booking():
    return {
        "lastname": faker.last_name(),
        "totalprice": faker.random_int(min=100, max=100000),
        "depositpaid": True,
        "bookingdates": {
            "checkin": "2024-04-05",
            "checkout": "2024-04-08"
        },
        "additionalneeds": "Cigars"
    }

@pytest.fixture
def negative_incorrect_parameter_booking():
    return {
        "firstname": faker.first_name(),
        "lastname": 123456,
        "totalprice": "abc123",
        "depositpaid": True,
        "bookingdates": {
            "checkin": "2024-04-05",
            "checkout": "2024-04-08"
        },
        "additionalneeds": "Cigars"
    }

@pytest.fixture
def get_all_bookings(auth_session):
    r = auth_session.get(f"{BASE_URL}/booking")
    r.raise_for_status()
    existing_ids = set()
    for item in r.json():
        booking_id = item["bookingid"]
        existing_ids.add(booking_id)
    if existing_ids:
        max_existing_id = max(existing_ids)
    else:
        max_existing_id = 0
    start = max_existing_id + 1000
    max_attempts = 50
    step = 100

    for attempt in range(max_attempts):
        candidate = start + attempt * step
        resp = auth_session.get(f"{BASE_URL}/booking/{candidate}")

        if resp.status_code == 404:
            return candidate
    return None