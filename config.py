"""
config.py
Central configuration for QRMaster Pro.

Three configs are provided:
  - DevelopmentConfig / ProductionConfig -> MySQL (via PyMySQL driver)
  - TestingConfig                        -> SQLite in-memory (fast, isolated tests)

Database credentials are read from environment variables (see .env.example).
Never hard-code real credentials here.
"""

import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class BaseConfig:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-key-change-me")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File uploads
    UPLOAD_FOLDER = os.environ.get(
        "UPLOAD_FOLDER", os.path.join(BASE_DIR, "app", "static", "uploads")
    )
    QR_FOLDER = os.path.join(UPLOAD_FOLDER, "qrcodes")
    LOGO_FOLDER = os.path.join(UPLOAD_FOLDER, "logos")
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_CONTENT_LENGTH", 5 * 1024 * 1024))  # 5MB
    ALLOWED_LOGO_EXTENSIONS = {"png", "jpg", "jpeg"}

    # Session / security
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    WTF_CSRF_ENABLED = True


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "mysql+pymysql://qrmaster_user:qrmaster_pass@localhost:3306/qrmaster_pro",
    )


class ProductionConfig(BaseConfig):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")
    SESSION_COOKIE_SECURE = True


class TestingConfig(BaseConfig):
    """
    Used only by the automated test-suite (pytest).
    Uses SQLite in-memory so tests run anywhere with no external DB server,
    while production/development continue to target MySQL.
    """
    TESTING = True
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False  # simplifies posting test forms


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}
