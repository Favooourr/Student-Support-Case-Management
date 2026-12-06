from app.services.audit import record_event
from uuid import uuid4

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)
from flask_login import current_user

from app.extensions import db
from app.models import SupportCase, CaseResponse, utc_now
from app.services.permissions import role_required
from app.services.security import encrypt_text, decrypt_text
from flask import abort

student = Blueprint(
    "student", __name__, url_prefix="/student"
)

CATEGORIES = (
    "Academic",
    "Financial",
    "Wellbeing",
    "Disability",
    "Accommodation",
    "Other"
)


@student.route("/cases", methods=["GET", "POST"])
@role_required("Student")
def cases():
    """Create and display the student's own support cases."""

    if request.method == "POST":

        category = request.form.get("category", "")
        description = request.form.get(
            "description", ""
        ).strip()

        if category not in CATEGORIES:
            flash("Select a valid support category.", "error")
            return redirect(url_for("student.cases"))

        if not 10 <= len(description) <= 3000:
            flash(
                "Description must contain 10-3000 characters.",
                "error"
            )
            return redirect(url_for("student.cases"))

        support_case = SupportCase(
            reference=str(uuid4()),
            student_id=current_user.id,
            category=category,
            description_encrypted=encrypt_text(description),
            status="New"
        )

       
        db.session.add(support_case)

        record_event(
            action="CASE_CREATED",
            resource_type="SupportCase",
            actor_id=current_user.id,
            resource_id=support_case.reference
        )

        db.session.commit()


        flash("Support request submitted successfully.", "success")

        return redirect(url_for("student.cases"))

    records = db.session.scalars(
        db.select(SupportCase)
        .where(
            SupportCase.student_id == current_user.id,
            SupportCase.is_archived.is_(False)
        )
        .order_by(SupportCase.created_at.desc())
    ).all()

    return render_template(
        "student_cases.html",
        cases=records,
        categories=CATEGORIES
    )


@student.route("/cases/<int:case_id>", methods=["GET", "POST"])
@role_required("Student")
def case_detail(case_id):
    """Allow students to access and respond to their own cases."""

    case = db.session.scalar(
        db.select(SupportCase).where(
            SupportCase.id == case_id,
            SupportCase.student_id == current_user.id,
            SupportCase.is_archived.is_(False)
        )
    )

    if case is None:
        abort(404)

    if request.method == "POST":

        if case.status != "Awaiting Student":
            abort(403)

        content = request.form.get("response", "").strip()

        if not 1 <= len(content) <= 3000:
            flash("Enter a valid response.", "error")
            return redirect(
                url_for("student.case_detail", case_id=case.id)
            )

        response = CaseResponse(
            case_id=case.id,
            author_id=current_user.id,
            content_encrypted=encrypt_text(content)
        )

        db.session.add(response)

        case.status = "In Progress"
        case.updated_at = utc_now()

        record_event(
            action="STUDENT_RESPONSE_ADDED",
            resource_type="SupportCase",
            actor_id=current_user.id,
            resource_id=case.reference
        )

        db.session.commit()

        flash("Response submitted successfully.", "success")

        return redirect(
            url_for("student.case_detail", case_id=case.id)
        )

    responses = db.session.scalars(
        db.select(CaseResponse)
        .where(CaseResponse.case_id == case.id)
        .order_by(CaseResponse.created_at)
    ).all()

    messages = [
        {
            "content": decrypt_text(response.content_encrypted),
            "author": (
                "You"
                if response.author_id == current_user.id
                else "Support Staff"
            ),
            "created_at": response.created_at
        }
        for response in responses
    ]

    return render_template(
        "student_case_detail.html",
        case=case,
        description=decrypt_text(case.description_encrypted),
        messages=messages
    )
