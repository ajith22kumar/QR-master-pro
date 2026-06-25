"""
tests/conftest.py
Shared pytest fixtures. Uses TestingConfig (SQLite in-memory) so the
suite runs anywhere without needing a real MySQL server.
"""

import pytest
from app import create_app
from app.extensions import db as _db


@pytest.fixture()
def app():
    app = create_app("testing")
    with app.app_context():
        _db.create_all()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def db(app):
    return _db


def register_user(client, username="alice", email="alice@example.com", password="StrongPass123"):
    return client.post(
        "/auth/register",
        data={
            "username": username,
            "email": email,
            "full_name": "Alice Example",
            "password": password,
            "confirm_password": password,
        },
        follow_redirects=True,
    )


def login_user(client, email="alice@example.com", password="StrongPass123"):
    return client.post(
        "/auth/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )
