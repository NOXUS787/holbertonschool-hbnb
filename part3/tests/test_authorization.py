from app import create_app
from app.extensions import db
from app.models.user import User
from config import TestingConfig


def setup_users():
    app = create_app(TestingConfig)
    with app.app_context():
        db.drop_all()
        db.create_all()
        regular = User(
            first_name="Regular",
            last_name="User",
            email="regular@example.com",
            password="Password123!",
            is_admin=False
        )
        admin = User(
            first_name="Admin",
            last_name="User",
            email="admin@example.com",
            password="Password123!",
            is_admin=True
        )
        db.session.add_all([regular, admin])
        db.session.commit()

    client = app.test_client()

    regular_token = client.post(
        "/api/v1/auth/login",
        json={
            "email": "regular@example.com",
            "password": "Password123!"
        }
    ).get_json()["access_token"]

    admin_token = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@example.com",
            "password": "Password123!"
        }
    ).get_json()["access_token"]

    return client, regular_token, admin_token


def test_regular_user_cannot_create_amenity():
    client, regular_token, _ = setup_users()
    response = client.post(
        "/api/v1/amenities/",
        headers={"Authorization": f"Bearer {regular_token}"},
        json={"name": "WiFi"}
    )
    assert response.status_code == 403


def test_admin_can_create_amenity():
    client, _, admin_token = setup_users()
    response = client.post(
        "/api/v1/amenities/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"name": "WiFi"}
    )
    assert response.status_code == 201
