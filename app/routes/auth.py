from app.services.audit import record_auth_event
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session
)
from flask_login import (
    login_user, logout_user,
    login_required, current_user
)

from app.extensions import db, limiter 
from app.models import User
from app.services.security import verify_password

auth = Blueprint("auth", __name__)


@auth.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():
    """Authenticate an existing user."""

    if current_user.is_authenticated:
        return redirect(url_for("index"))

    if request.method == "POST":
        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter your credentials.", "error")
            return render_template("login.html"), 400

        if len(email) > 254 or len(password) > 128:
            flash("Invalid email or password.", "error")
            return render_template("login.html"), 400

        user = db.session.scalar(
            db.select(User).where(User.email == email)
        )

        if (
            user
            and user.is_active
            and verify_password(user.password_hash, password)
        ):
            session.clear()
            login_user(user)
            session.permanent = True
            session["session_version"] = user.session_version
            record_auth_event(
                "LOGIN_ACCEPTED",
                actor_id=user.id
            )

            return redirect(url_for("index"))
        record_auth_event(
            "LOGIN_FAILED",
            outcome="Failure"
        )
        flash("Invalid email or password.", "error")

    return render_template("login.html")


@auth.post("/logout")
@login_required
def logout():
    """Terminate the session and record the event."""

    actor_id = current_user.id

    logout_user()
    session.clear()

    record_auth_event(
        "LOGOUT",
        actor_id=actor_id,
        required=False
    )

    return redirect(url_for("auth.login"))
