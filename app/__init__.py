
import os
import click

from dotenv import load_dotenv
from flask import Flask, session, redirect, url_for, abort
from flask_login import login_required, current_user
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

    from .models import User
    from .routes.auth import auth

    app.register_blueprint(auth) 
    from .routes.dashboard import dashboard

    app.register_blueprint(dashboard)
    from .routes.admin import admin

    app.register_blueprint(admin)
    from .routes.student import student

    app.register_blueprint(student)    
    from .routes.staff import staff
    
    app.register_blueprint(staff)
    @login_manager.user_loader
    def load_user(user_id):
        """Reject invalid or revoked user sessions."""

        try:
            user = db.session.get(User, int(user_id))
        except (TypeError, ValueError):
            return None

        if not user or not user.is_active:
            return None

        if session.get("session_version") != user.session_version:
            return None

        return user

    @app.cli.command("init-db")
    def init_db():
        """Create the configured database tables."""
        db.create_all()
        print("Database tables initialised.")

    @app.cli.command("create-admin")
    @click.password_option()
    def create_admin(password):
        """Provision an administrator account securely."""
        from .services.security import hash_password

        email = "admin@example.test"

        existing = db.session.scalar(
            db.select(User).where(User.email == email)
        )

        if existing:
            raise click.ClickException(
                "Administrator account already exists."
            )

        if not 12 <= len(password) <= 128:
            raise click.ClickException(
                "Password must contain 12-128 characters."
            )

        admin = User(
            full_name="System Administrator",
            email=email,
            password_hash=hash_password(password),
            role="Administrator",
            is_active=True
        )

        db.session.add(admin)
        db.session.commit()

        click.echo("Administrator created successfully.")


    
    @app.get("/")
    @login_required
    def index():
        """Redirect users to their authorised dashboard."""

        endpoints = {
            "Student": "dashboard.student",
            "Staff": "dashboard.staff",
            "Administrator": "dashboard.admin",
        }

        endpoint = endpoints.get(current_user.role)

        if endpoint is None:
            abort(403)

        return redirect(url_for(endpoint))

    return app
