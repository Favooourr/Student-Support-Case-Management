
import os

from dotenv import load_dotenv
from flask import Flask
from cryptography.fernet import Fernet

from .extensions import db, login_manager, csrf


def create_app(test_config=None):
    """Create and configure the Flask application."""

    load_dotenv()

    from .config import Config

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)

    if test_config is not None:
        app.config.update(test_config)

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("Missing application secret key.")

    if not app.config.get("ENCRYPTION_KEY"):
        raise RuntimeError("Missing encryption key.")

    Fernet(app.config["ENCRYPTION_KEY"])

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    from . import models

    @app.cli.command("init-db")
    def init_db():
        """Create the configured database tables."""
        db.create_all()
        print("Database tables initialised.")
    @app.get("/")
    def index():
        return "Student Support Case Management System"

    return app
