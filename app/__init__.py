
import os
import click

from dotenv import load_dotenv
from flask import Flask, session, redirect, url_for, abort
from flask_login import login_required, current_user
from cryptography.fernet import Fernet

from .extensions import db, login_manager, csrf, limiter
from flask import request, render_template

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
    limiter.init_app(app)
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

    @app.after_request
    def apply_security_headers(response):
        """Apply defence-in-depth browser protections."""

        response.headers["X-Content-Type-Options"] = "nosniff"

        response.headers["X-Frame-Options"] = "DENY"

        response.headers["Referrer-Policy"] = "no-referrer"

        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=()"
        )

        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "img-src 'self' data:; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "form-action 'self'; "
            "frame-ancestors 'none'"
        )

        response.headers["Cache-Control"] = "no-store"

        if request.is_secure:
            response.headers["Strict-Transport-Security"] = (
                "max-age=31536000"
            )

        return response

    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(413)
    @app.errorhandler(429)
    @app.errorhandler(500)
    @app.errorhandler(503)
    def handle_error(error):
        """Return safe error messages without internal details."""

        messages = {
            400: "Invalid or expired request. Please try again.",
            403: "You do not have permission to access this resource.",
            404: "The requested resource could not be found.",
            413: "The submitted request is too large.",
            429: "Too many requests. Please try again shortly.",
            500: "An unexpected error occurred.",
            503: "The service is temporarily unavailable."
        }

        if error.code == 500:
            db.session.rollback()

        response = error.get_response()

        response.set_data(
            render_template(
                "error.html",
                code=error.code,
                message=messages.get(
                    error.code,
                    "Unable to complete the request."
                )
            )
        )

        return response


    return app
