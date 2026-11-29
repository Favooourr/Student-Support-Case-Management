
import os
from datetime import timedelta


class Config:
    """Central application and security configuration."""

    SECRET_KEY = os.getenv("SECRET_KEY")
    ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY")

    SQLALCHEMY_DATABASE_URI = "sqlite:///identity.db"

    SQLALCHEMY_BINDS = {
        "cases": "sqlite:///cases.db",
        "audit": "sqlite:///audit.db",
    }

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = (
        os.getenv("APP_ENV") != "development"
    )

    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)

    WTF_CSRF_ENABLED = True
    MAX_CONTENT_LENGTH = 64 * 1024

    DEBUG = False
