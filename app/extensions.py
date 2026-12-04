
import sqlite3

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from sqlalchemy import event
from sqlalchemy.engine import Engine


db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri="memory://",
    headers_enabled=True
)

login_manager.login_view = "auth.login"
login_manager.session_protection = "strong"


@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(connection, record):
    """Enforce SQLite foreign key constraints."""

    if isinstance(connection, sqlite3.Connection):

        previous = connection.autocommit

        try:
            connection.autocommit = True

            cursor = connection.cursor()

            try:
                cursor.execute("PRAGMA foreign_keys=ON")
            finally:
                cursor.close()

        finally:
            connection.autocommit = previous
