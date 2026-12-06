from app.services.audit import record_event
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)
from sqlalchemy.exc import IntegrityError
from email_validator import validate_email, EmailNotValidError

from app.extensions import db
from app.models import (
    User, SupportCase, CaseResponse,
    InternalNote, AuditEvent, utc_now
)
from datetime import timedelta, timezone
from flask_login import current_user
from sqlalchemy.exc import SQLAlchemyError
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
            db.session.flush()

            record_event(
                action="USER_CREATED",
                resource_type="User",
                actor_id=current_user.id,
                resource_id=user.id
            )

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

        record_event(
            action="CASE_ASSIGNED",
            resource_type="SupportCase",
            actor_id=current_user.id,
            resource_id=support_case.reference
        )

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



@admin.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@role_required("Administrator")
def edit_user(user_id):
    """Update authorised student and staff accounts."""

    account = db.session.get(User, user_id)

    if account is None:
        abort(404)

    if account.role not in ("Student", "Staff"):
        abort(403)

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        student_id = request.form.get("student_id", "").strip()
        course = request.form.get("course", "").strip()
        active = request.form.get("active", "")

        if not 1 <= len(full_name) <= 120:
            flash("Invalid full name.", "error")
            return redirect(url_for("admin.edit_user", user_id=user_id))

        if active not in ("yes", "no"):
            abort(400)

        if account.role == "Student":
            if not 1 <= len(student_id) <= 30:
                flash("Invalid student ID.", "error")
                return redirect(url_for("admin.edit_user", user_id=user_id))

            if not 1 <= len(course) <= 150:
                flash("Invalid course.", "error")
                return redirect(url_for("admin.edit_user", user_id=user_id))

        if account.role == "Staff" and active == "no":

            assigned_case = db.session.scalar(
                db.select(SupportCase).where(
                    SupportCase.assigned_staff_id == account.id,
                    SupportCase.status != "Closed",
                    SupportCase.is_archived.is_(False)
                ).limit(1)
            )

            if assigned_case:
                flash("Reassign open cases before deactivation.", "error")
                return redirect(url_for("admin.edit_user", user_id=user_id))

        account.full_name = full_name

        if account.role == "Student":
            account.student_id = student_id
            account.course = course

        
        new_status = active == "yes"
        status_changed = account.is_active != new_status

        if status_changed:
            account.session_version += 1

        account.is_active = new_status

        action = "USER_UPDATED"

        if status_changed:
            action = (
                "USER_REACTIVATED"
                if new_status
                else "USER_DEACTIVATED"
            )

        try:
            record_event(
                action=action,
                resource_type="User",
                actor_id=current_user.id,
                resource_id=account.id
            )

            db.session.commit()

        except IntegrityError:
            db.session.rollback()
            flash("Student ID already exists.", "error")
            return redirect(url_for("admin.edit_user", user_id=user_id))

        flash("Account updated successfully.", "success")
        return redirect(url_for("admin.users"))

    return render_template(
        "edit_user.html",
        account=account
    )



RETENTION_DAYS = 30


@admin.route("/case-lifecycle", methods=["GET", "POST"])
@role_required("Administrator")
def case_lifecycle():
    """Manage closed and archived support records."""

    if request.method == "POST":

        case_id = request.form.get("case_id", type=int)
        action = request.form.get("action", "")

        if case_id is None:
            abort(400)

        case = db.session.get(SupportCase, case_id)

        if case is None:
            abort(404)

        if case.status != "Closed":
            abort(403)

        reference = case.reference
        now = utc_now()

        if action == "archive":

            if case.is_archived:
                abort(400)

            case.is_archived = True
            case.archived_at = now
            case.updated_at = now

            event_action = "CASE_ARCHIVED"
            message = "Case archived successfully."

        elif action == "restore":

            if not case.is_archived:
                abort(400)

            case.is_archived = False
            case.archived_at = None
            case.updated_at = now

            event_action = "CASE_RESTORED"
            message = "Case restored successfully."

        elif action == "delete":

            if not case.is_archived or not case.archived_at:
                abort(403)

            archived_at = case.archived_at

            if archived_at.tzinfo is None:
                archived_at = archived_at.replace(
                    tzinfo=timezone.utc
                )

            if now - archived_at < timedelta(
                days=RETENTION_DAYS
            ):
                flash(
                    "The retention period has not ended.",
                    "error"
                )
                return redirect(
                    url_for("admin.case_lifecycle")
                )

            confirmation = request.form.get(
                "confirmation", ""
            ).strip()

            if confirmation != reference:
                flash(
                    "Case reference confirmation is incorrect.",
                    "error"
                )
                return redirect(
                    url_for("admin.case_lifecycle")
                )

            db.session.execute(
                db.delete(InternalNote).where(
                    InternalNote.case_id == case.id
                )
            )

            db.session.execute(
                db.delete(CaseResponse).where(
                    CaseResponse.case_id == case.id
                )
            )

            db.session.delete(case)

            event_action = "CASE_DELETED"
            message = "Case deleted successfully."

        else:
            abort(400)

        event = AuditEvent(
            actor_id=current_user.id,
            action=event_action,
            resource_type="SupportCase",
            resource_id=reference,
            outcome="Success"
        )

        db.session.add(event)

        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()

            flash(
                "Operation could not be completed.",
                "error"
            )
            return redirect(
                url_for("admin.case_lifecycle")
            )

        flash(message, "success")

        return redirect(url_for("admin.case_lifecycle"))

    records = db.session.scalars(
        db.select(SupportCase)
        .where(SupportCase.status == "Closed")
        .order_by(SupportCase.updated_at.desc())
    ).all()

    return render_template(
        "case_lifecycle.html",
        cases=records,
        retention_days=RETENTION_DAYS
    )



@admin.get("/audit")
@role_required("Administrator")
def audit_logs():
    """Display recent audit events to administrators."""

    events = db.session.scalars(
        db.select(AuditEvent)
        .order_by(
            AuditEvent.created_at.desc(),
            AuditEvent.id.desc()
        )
        .limit(100)
    ).all()

    return render_template(
        "audit_logs.html",
        events=events
    )
