
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)
from sqlalchemy.exc import IntegrityError
from email_validator import validate_email, EmailNotValidError

from app.extensions import db
from app.models import User, SupportCase
from flask import abort
from app.services.permissions import role_required
from app.services.security import hash_password

admin = Blueprint("admin", __name__, url_prefix="/admin")


@admin.route("/users", methods=["GET", "POST"])
@role_required("Administrator")
def users():
    """Allow administrators to provision student and staff accounts."""

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "")
        student_id = request.form.get("student_id", "").strip()
        course = request.form.get("course", "").strip()

        if role not in ("Student", "Staff"):
            flash("Invalid account role.", "error")
            return redirect(url_for("admin.users"))

        if not 1 <= len(full_name) <= 120:
            flash("Enter a valid full name.", "error")
            return redirect(url_for("admin.users"))

        try:
            email = validate_email(
                email,
                check_deliverability=False,
                test_environment=True
            ).normalized.lower()
        except EmailNotValidError:
            flash("Enter a valid email address.", "error")
            return redirect(url_for("admin.users"))

        if not 12 <= len(password) <= 128:
            flash("Password must contain 12-128 characters.", "error")
            return redirect(url_for("admin.users"))

        if role == "Student":
            if not 1 <= len(student_id) <= 30:
                flash("Enter a valid student ID.", "error")
                return redirect(url_for("admin.users"))

            if not 1 <= len(course) <= 150:
                flash("Enter a valid course.", "error")
                return redirect(url_for("admin.users"))
        else:
            student_id = None
            course = None

        user = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            role=role,
            student_id=student_id,
            course=course,
            is_active=True
        )

        try:
            db.session.add(user)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Email or student ID already exists.", "error")
            return redirect(url_for("admin.users"))

        flash("Account created successfully.", "success")
        return redirect(url_for("admin.users"))

    accounts = db.session.scalars(
        db.select(User).order_by(User.full_name)
    ).all()

    return render_template(
        "admin_users.html",
        accounts=accounts
    )



@admin.route("/cases", methods=["GET", "POST"])
@role_required("Administrator")
def cases():
    """Manage support case allocation."""

    if request.method == "POST":

        case_id = request.form.get("case_id", type=int)
        staff_id = request.form.get("staff_id", type=int)

        if case_id is None or staff_id is None:
            flash("Invalid case or staff selection.", "error")
            return redirect(url_for("admin.cases"))

        support_case = db.session.get(SupportCase, case_id)
        staff_member = db.session.get(User, staff_id)

        if not support_case:
            abort(404)

        if support_case.is_archived or support_case.status == "Closed":
            flash("This case cannot be reassigned.", "error")
            return redirect(url_for("admin.cases"))

        if (
            not staff_member
            or staff_member.role != "Staff"
            or not staff_member.is_active
        ):
            flash("Select an active staff member.", "error")
            return redirect(url_for("admin.cases"))

        support_case.assigned_staff_id = staff_member.id

        db.session.commit()

        flash("Case assigned successfully.", "success")
        return redirect(url_for("admin.cases"))

    records = db.session.scalars(
        db.select(SupportCase)
        .where(SupportCase.is_archived.is_(False))
        .order_by(SupportCase.created_at.desc())
    ).all()

    staff_members = db.session.scalars(
        db.select(User).where(
            User.role == "Staff",
            User.is_active.is_(True)
        )
    ).all()

    return render_template(
        "admin_cases.html",
        cases=records,
        staff_members=staff_members
    )
