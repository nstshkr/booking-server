import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

SQLALCHEMY_TEST_DB = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_TEST_DB, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def make_admin(email: str):
    from app import models
    db = TestingSessionLocal()
    u = db.query(models.User).filter(models.User.email == email).first()
    u.is_admin = True
    db.commit()
    db.close()


def register_and_login(email="a@b.com", password="secret"):
    client.post("/auth/register", json={"email": email, "password": password})
    r = client.post("/auth/login", data={"username": email, "password": password})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_health():
    assert client.get("/health").status_code == 200


def test_booking_conflict():
    headers = register_and_login()
    make_admin("a@b.com")
    room = client.post("/rooms", json={"name": "Room 1", "capacity": 4}, headers=headers)
    room_id = room.json()["id"]
    payload = {
        "room_id": room_id,
        "start_time": "2030-01-01T10:00:00",
        "end_time": "2030-01-01T12:00:00",
    }
    assert client.post("/bookings", json=payload, headers=headers).status_code == 201
    assert client.post("/bookings", json=payload, headers=headers).status_code == 409


def test_cancel_frees_slot():
    headers = register_and_login()
    make_admin("a@b.com")
    room = client.post("/rooms", json={"name": "Room 2", "capacity": 4}, headers=headers)
    room_id = room.json()["id"]
    payload = {
        "room_id": room_id,
        "start_time": "2030-01-01T10:00:00",
        "end_time": "2030-01-01T12:00:00",
    }
    b = client.post("/bookings", json=payload, headers=headers).json()
    client.patch(f"/bookings/{b['id']}/cancel", headers=headers)
    assert client.post("/bookings", json=payload, headers=headers).status_code == 201


def test_cannot_cancel_foreign_booking():
    h1 = register_and_login("u1@b.com")
    make_admin("u1@b.com")
    room = client.post("/rooms", json={"name": "Room 3"}, headers=h1)
    room_id = room.json()["id"]
    b = client.post(
        "/bookings",
        json={
            "room_id": room_id,
            "start_time": "2030-01-01T10:00:00",
            "end_time": "2030-01-01T12:00:00",
        },
        headers=h1,
    ).json()

    h2 = register_and_login("u2@b.com")
    r = client.patch(f"/bookings/{b['id']}/cancel", headers=h2)
    assert r.status_code == 403