
from datetime import datetime, timezone

from flask_login import UserMixin

from .extensions import db


def utc_now():
    """Return the current UTC time."""
    return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    """Identity and authentication database model."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(30), unique=True)
    full_name = db.Column(db.String(120), nullable=False)

    email = db.Column(
        db.String(254),
        unique=True,
        nullable=False
    )

    course = db.Column(db.String(150))

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(db.String(20), nullable=False)

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    session_version = db.Column(
        db.Integer,
        nullable=False,
        default=1
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=utc_now,
        nullable=False
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False
    )

    __table_args__ = (
        db.CheckConstraint(
            "role IN ('Student', 'Staff', 'Administrator')",
            name="valid_user_role"
        ),
        db.CheckConstraint(
            "role != 'Student' OR "
            "(student_id IS NOT NULL AND course IS NOT NULL)",
            name="required_student_details"
        ),
    )

class SupportCase(db.Model):
    """Stores student support requests."""

    __bind_key__ = "cases"
    __tablename__ = "support_cases"

    id = db.Column(db.Integer, primary_key=True)
    reference = db.Column(
        db.String(36), unique=True, nullable=False
    )
    student_id = db.Column(
        db.Integer, nullable=False, index=True
    )
    category = db.Column(db.String(30), nullable=False)
    description_encrypted = db.Column(
        db.Text, nullable=False
    )
    status = db.Column(
        db.String(20), default="New", nullable=False
    )
    assigned_staff_id = db.Column(db.Integer, index=True)
    is_archived = db.Column(
        db.Boolean, default=False, nullable=False
    )
    created_at = db.Column(
        db.DateTime, default=utc_now, nullable=False
    )
    updated_at = db.Column(
        db.DateTime, default=utc_now,
        onupdate=utc_now, nullable=False
    )
    closed_at = db.Column(db.DateTime)
    archived_at = db.Column(db.DateTime)

    __table_args__ = (
        db.CheckConstraint(
            "category IN ('Academic', 'Financial', "
            "'Wellbeing', 'Disability', "
            "'Accommodation', 'Other')",
            name="valid_case_category"
        ),
        db.CheckConstraint(
            "status IN ('New', 'In Progress', "
            "'Awaiting Student', 'Closed')",
            name="valid_case_status"
        ),
    )



class CaseResponse(db.Model):
    """Stores encrypted case communications."""

    __bind_key__ = "cases"
    __tablename__ = "case_responses"

    id = db.Column(db.Integer, primary_key=True)

    case_id = db.Column(
        db.Integer,
        db.ForeignKey("support_cases.id"),
        nullable=False,
        index=True
    )

    author_id = db.Column(db.Integer, nullable=False)
    content_encrypted = db.Column(db.Text, nullable=False)

    created_at = db.Column(
        db.DateTime, default=utc_now, nullable=False
    )


class InternalNote(db.Model):
    """Stores confidential staff-only notes."""

    __bind_key__ = "cases"
    __tablename__ = "internal_notes"

    id = db.Column(db.Integer, primary_key=True)

    case_id = db.Column(
        db.Integer,
        db.ForeignKey("support_cases.id"),
        nullable=False,
        index=True
    )

    staff_id = db.Column(db.Integer, nullable=False)
    content_encrypted = db.Column(db.Text, nullable=False)

    created_at = db.Column(
        db.DateTime, default=utc_now, nullable=False
    )


class AuditEvent(db.Model):
    """Records security and operational activities."""

    __bind_key__ = "audit"
    __tablename__ = "audit_events"

    id = db.Column(db.Integer, primary_key=True)
    actor_id = db.Column(db.Integer)
    action = db.Column(db.String(100), nullable=False)
    resource_type = db.Column(db.String(50), nullable=False)
    resource_id = db.Column(db.String(100))
    outcome = db.Column(db.String(20), nullable=False)

    created_at = db.Column(
        db.DateTime, default=utc_now, nullable=False
    )

    __table_args__ = (
        db.CheckConstraint(
            "outcome IN ('Success', 'Failure')",
            name="valid_audit_outcome"
        ),
    )
