from app.services.audit import record_event
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, abort
)
from flask_login import current_user

from app.extensions import db
from app.models import SupportCase, InternalNote, CaseResponse, utc_now
from app.services.permissions import role_required
from app.services.security import encrypt_text, decrypt_text


staff = Blueprint("staff", __name__, url_prefix="/staff")


STATUS_TRANSITIONS = {
    "New": ("In Progress",),
    "In Progress": ("Awaiting Student", "Closed"),
    "Awaiting Student": ("In Progress",),
    "Closed": ()
}


@staff.get("/cases")
@role_required("Staff")
def cases():
    """Display only cases assigned to the current staff member."""

    records = db.session.scalars(
        db.select(SupportCase)
        .where(
            SupportCase.assigned_staff_id == current_user.id,
            SupportCase.is_archived.is_(False)
        )
        .order_by(SupportCase.created_at.desc())
    ).all()

    return render_template("staff_cases.html", cases=records)


@staff.route("/cases/<int:case_id>", methods=["GET", "POST"])
@role_required("Staff")
def case_detail(case_id):
    """Manage an authorised support case."""

    case = db.session.scalar(
        db.select(SupportCase).where(
            SupportCase.id == case_id,
            SupportCase.assigned_staff_id == current_user.id,
            SupportCase.is_archived.is_(False)
        )
    )

    if case is None:
        abort(404)

    if request.method == "POST":

        if case.status == "Closed":
            abort(403)

        action = request.form.get("action", "")

        if action == "update_status":

            new_status = request.form.get("status", "")

            if new_status not in STATUS_TRANSITIONS.get(
                case.status, ()
            ):
                flash("Invalid status transition.", "error")
                return redirect(
                    url_for("staff.case_detail", case_id=case.id)
                )

            case.status = new_status
            case.updated_at = utc_now()

            if new_status == "Closed":
                case.closed_at = utc_now()

            flash("Case status updated successfully.", "success")

        elif action == "add_note":

            content = request.form.get("note", "").strip()

            if not 1 <= len(content) <= 3000:
                flash("Enter a valid internal note.", "error")
                return redirect(
                    url_for("staff.case_detail", case_id=case.id)
                )

            note = InternalNote(
                case_id=case.id,
                staff_id=current_user.id,
                content_encrypted=encrypt_text(content)
            )

            db.session.add(note)
            case.updated_at = utc_now()

            flash("Confidential note saved.", "success")

        
        elif action == "send_message":

            if case.status not in (
                "In Progress", "Awaiting Student"
            ):
                abort(403)

            content = request.form.get(
                "message", ""
            ).strip()

            if not 1 <= len(content) <= 3000:
                flash("Enter a valid message.", "error")
                return redirect(
                    url_for("staff.case_detail", case_id=case.id)
                )

            response = CaseResponse(
                case_id=case.id,
                author_id=current_user.id,
                content_encrypted=encrypt_text(content)
            )

            db.session.add(response)

            case.status = "Awaiting Student"
            case.updated_at = utc_now()

            flash("Message sent successfully.", "success")

       
        else:
            abort(400)

        audit_actions = {
            "update_status": "CASE_STATUS_UPDATED",
            "add_note": "INTERNAL_NOTE_ADDED",
            "send_message": "STAFF_MESSAGE_SENT"
        }

        record_event(
            action=audit_actions[action],
            resource_type="SupportCase",
            actor_id=current_user.id,
            resource_id=case.reference
        )

        db.session.commit()

        return redirect(
            url_for("staff.case_detail", case_id=case.id)
        )

    notes = db.session.scalars(
        db.select(InternalNote)
        .where(InternalNote.case_id == case.id)
        .order_by(InternalNote.created_at.desc())
    ).all()

    decrypted_notes = [
        {
            "content": decrypt_text(note.content_encrypted),
            "created_at": note.created_at
        }
        for note in notes
    ]


    responses = db.session.scalars(
        db.select(CaseResponse)
        .where(CaseResponse.case_id == case.id)
        .order_by(CaseResponse.created_at, CaseResponse.id)
    ).all()

    messages = [
        {
            "content": decrypt_text(response.content_encrypted),
            "author": (
                "You"
                if response.author_id == current_user.id
                else "Student"
                if response.author_id == case.student_id
                else "Support Staff"
            ),
            "created_at": response.created_at
        }
        for response in responses
    ]


    return render_template(
        "staff_case_detail.html",
        case=case,
        description=decrypt_text(case.description_encrypted),
        notes=decrypted_notes,
                messages=messages,
        transitions=STATUS_TRANSITIONS.get(case.status, ())
    )
