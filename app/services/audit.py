
from flask import current_app, abort
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models import AuditEvent


def record_event(
    action,
    resource_type,
    actor_id=None,
    resource_id=None,
    outcome="Success"
):
    """Add an audit event to the current database session."""

    event = AuditEvent(
        actor_id=actor_id,
        action=action,
        resource_type=resource_type,
        resource_id=(
            str(resource_id)
            if resource_id is not None
            else None
        ),
        outcome=outcome
    )

    db.session.add(event)


def record_auth_event(
    action,
    actor_id=None,
    outcome="Success",
    required=True
):
    """Persist an authentication-related audit event."""

    try:
        record_event(
            action=action,
            resource_type="Authentication",
            actor_id=actor_id,
            outcome=outcome
        )

        db.session.commit()

    except SQLAlchemyError:
        db.session.rollback()

        current_app.logger.error(
            "Authentication audit write failed."
        )

        if required:
            abort(503)
