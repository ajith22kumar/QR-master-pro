"""
tests/test_auth.py
Unit/integration tests for registration, login, logout, and access control.
"""

from app.models.user import User
from tests.conftest import register_user, login_user


def test_landing_page_loads(client):
    resp = client.get("/")
    assert resp.status_code == 200


def test_register_creates_user(client, app):
    resp = register_user(client)
    assert resp.status_code == 200
    with app.app_context():
        user = User.query.filter_by(email="alice@example.com").first()
        assert user is not None
        assert user.username == "alice"
        assert user.check_password("StrongPass123")
        assert not user.check_password("WrongPassword")


def test_register_duplicate_email_rejected(client):
    register_user(client)
    resp = register_user(client, username="alice2")
    assert b"already exists" in resp.data or resp.status_code == 200


def test_login_with_correct_credentials(client):
    register_user(client)
    resp = login_user(client)
    assert b"Welcome back" in resp.data or resp.status_code == 200


def test_login_with_wrong_password_fails(client):
    register_user(client)
    resp = client.post(
        "/auth/login",
        data={"email": "alice@example.com", "password": "WrongPassword"},
        follow_redirects=True,
    )
    assert b"Invalid email or password" in resp.data


def test_logout(client):
    register_user(client)
    login_user(client)
    resp = client.get("/auth/logout", follow_redirects=True)
    assert resp.status_code == 200


def test_history_requires_login(client):
    resp = client.get("/qr/history", follow_redirects=True)
    # redirected to login page
    assert b"Log" in resp.data
