from app import create_app
from app.extensions import db
from app.models.user import User
from config import TestingConfig


def build_client():
    app = create_app(TestingConfig)
    with app.app_context():
        db.drop_all()
        db.create_all()
    return app, app.test_client()


def test_password_is_hashed_and_not_serialized():
    app, client = build_client()
    response = client.post(
        "/api/v1/users/",
        json={
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "jane@example.com",
            "password": "Password123!"
        }
    )
    assert response.status_code == 201
    assert "password" not in response.get_json()

    with app.app_context():
        user = db.session.execute(
            db.select(User).where(User.email == "jane@example.com")
        ).scalar_one()
        assert user.password != "Password123!"
        assert user.verify_password("Password123!")


def test_login_returns_access_token():
    _, client = build_client()
    client.post(
        "/api/v1/users/",
        json={
            "first_name": "Jane",
            "last_name": "Doe",
            "email": "jane@example.com",
            "password": "Password123!"
        }
    )
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "jane@example.com",
            "password": "Password123!"
        }
    )
    assert response.status_code == 200
    assert "access_token" in response.get_json()
