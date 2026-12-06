
import re
import secrets

import pytest
from cryptography.fernet import Fernet

from app import create_app
from app.extensions import db
from app.models import User
from app.services.security import hash_password


TEST_PASSWORD = "SyntheticTesting123!"


@pytest.fixture
def app():
    application = create_app({
        "TESTING": True,
        "SECRET_KEY": secrets.token_hex(32),
        "ENCRYPTION_KEY": Fernet.generate_key().decode(),
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_BINDS": {
            "cases": "sqlite:///:memory:",
            "audit": "sqlite:///:memory:"
        },
        "SESSION_COOKIE_SECURE": False,
        "WTF_CSRF_ENABLED": True
    })

    with application.app_context():
        db.create_all()

        administrator = User(
            full_name="Test Administrator",
            email="admin@example.test",
            password_hash=hash_password(TEST_PASSWORD),
            role="Administrator",
            is_active=True
        )

        student = User(
            full_name="Test Student",
            email="student@example.test",
            student_id="TEST001",
            course="Test Course",
            password_hash=hash_password(TEST_PASSWORD),
            role="Student",
            is_active=True
        )

        db.session.add_all([administrator, student])
        db.session.commit()

    try:
        yield application

    finally:
        with application.app_context():
            db.session.remove()

            try:
                db.drop_all()

            finally:
                db.session.remove()

                for engine in db.engines.values():
                    engine.dispose()





@pytest.fixture
def client(app):
    return app.test_client()


def login(client, email, password=TEST_PASSWORD):
    page = client.get("/login")

    token = re.search(
        r'name="csrf_token"\s+value="([^"]+)"',
        page.get_data(as_text=True)
    ).group(1)

    return client.post("/login", data={
        "email": email,
        "password": password,
        "csrf_token": token
    }, follow_redirects=True)


def test_unauthenticated_access(client):
    response = client.get("/admin/dashboard")
    assert response.status_code == 302
    assert "/login" in response.location


def test_valid_login(client):
    response = login(client, "admin@example.test")
    assert response.status_code == 200
    assert b"Administrator Dashboard" in response.data


def test_invalid_password(client):
    response = login(
        client,
        "admin@example.test",
        "IncorrectPassword"
    )
    assert b"Invalid email or password" in response.data


def test_csrf_protection(client):
    response = client.post("/login", data={
        "email": "admin@example.test",
        "password": TEST_PASSWORD
    })
    assert response.status_code == 400


def test_administrator_role_restriction(client):
    login(client, "admin@example.test")

    response = client.get("/student/dashboard")
    assert response.status_code == 403


def test_student_cannot_access_audit(client):
    login(client, "student@example.test")

    response = client.get("/admin/audit")
    assert response.status_code == 403


def test_security_headers(client):
    response = client.get("/login")

    assert response.headers["X-Frame-Options"] == "DENY"

    assert response.headers[
        "X-Content-Type-Options"
    ] == "nosniff"

    assert "Content-Security-Policy" in response.headers
    assert response.headers["Cache-Control"] == "no-store"


def test_foreign_key_enforcement(app):
    with app.app_context():
        for engine in db.engines.values():
            with engine.connect() as connection:
                result = connection.exec_driver_sql(
                    "PRAGMA foreign_keys"
                ).scalar()

                assert result == 1



from datetime import timedelta
from uuid import uuid4

from app.models import (
    SupportCase, CaseResponse,
    InternalNote, AuditEvent, utc_now
)

from app.services.security import (
    verify_password, encrypt_text, decrypt_text
)


def post_form(client, path, data):
    page = client.get(path)

    token = re.search(
        r'name="csrf_token"\s+value="([^"]+)"',
        page.get_data(as_text=True)
    ).group(1)

    return client.post(
        path,
        data={**data, "csrf_token": token},
        follow_redirects=True
    )


def test_password_hashing():
    first = hash_password(TEST_PASSWORD)
    second = hash_password(TEST_PASSWORD)

    assert first.startswith("$argon2id$")
    assert first != second
    assert verify_password(first, TEST_PASSWORD)
    assert not verify_password(first, "WrongPassword")


def test_encryption(app):
    with app.app_context():
        original = "Synthetic confidential information"
        encrypted = encrypt_text(original)

        assert encrypted != original
        assert decrypt_text(encrypted) == original


@pytest.fixture
def case_data(app):
    with app.app_context():

        student = db.session.scalar(
            db.select(User).where(
                User.email == "student@example.test"
            )
        )

        other_student = User(
            full_name="Second Test Student",
            email="other@example.test",
            student_id="TEST002",
            course="Test Course",
            password_hash=hash_password(TEST_PASSWORD),
            role="Student",
            is_active=True
        )

        staff = User(
            full_name="Test Support Staff",
            email="staff@example.test",
            password_hash=hash_password(TEST_PASSWORD),
            role="Staff",
            is_active=True
        )

        db.session.add_all([other_student, staff])
        db.session.flush()

        first = SupportCase(
            reference=str(uuid4()),
            student_id=student.id,
            assigned_staff_id=staff.id,
            category="Academic",
            description_encrypted=encrypt_text(
                "Synthetic academic support request."
            ),
            status="In Progress"
        )

        second = SupportCase(
            reference=str(uuid4()),
            student_id=other_student.id,
            category="Financial",
            description_encrypted=encrypt_text(
                "Another student's confidential request."
            ),
            status="New"
        )

        db.session.add_all([first, second])
        db.session.flush()

        note = InternalNote(
            case_id=first.id,
            staff_id=staff.id,
            content_encrypted=encrypt_text(
                "Confidential staff-only test note."
            )
        )

        db.session.add(note)
        db.session.commit()

        return {
            "first": first.id,
            "second": second.id,
            "staff": staff.id,
            "reference": first.reference
        }


def test_student_case_ownership(client, case_data):
    login(client, "student@example.test")

    own_case = client.get(
        f"/student/cases/{case_data['first']}"
    )

    other_case = client.get(
        f"/student/cases/{case_data['second']}"
    )

    assert own_case.status_code == 200
    assert other_case.status_code == 404


def test_confidential_note_isolation(client, case_data):
    login(client, "student@example.test")

    response = client.get(
        f"/student/cases/{case_data['first']}"
    )

    assert response.status_code == 200
    assert b"Confidential staff-only test note." not in response.data


def test_staff_assignment_restriction(client, case_data):
    login(client, "staff@example.test")

    assigned = client.get(
        f"/staff/cases/{case_data['first']}"
    )

    unassigned = client.get(
        f"/staff/cases/{case_data['second']}"
    )

    assert assigned.status_code == 200
    assert b"Confidential staff-only test note." in assigned.data
    assert unassigned.status_code == 404


def test_case_creation_encrypted(app, client):
    login(client, "student@example.test")

    description = "Synthetic request for academic guidance."

    response = post_form(
        client,
        "/student/cases",
        {
            "category": "Academic",
            "description": description
        }
    )

    assert response.status_code == 200
    assert b"Support request submitted successfully" in response.data

    with app.app_context():

        case = db.session.scalar(
            db.select(SupportCase)
        )

        assert case is not None
        assert case.status == "New"
        assert case.description_encrypted != description
        assert decrypt_text(
            case.description_encrypted
        ) == description

        event = db.session.scalar(
            db.select(AuditEvent).where(
                AuditEvent.action == "CASE_CREATED"
            )
        )

        assert event is not None
        assert event.resource_id == case.reference


def test_authentication_audit(app, client):
    login(
        client,
        "admin@example.test",
        "IncorrectPassword"
    )

    login(client, "admin@example.test")

    with app.app_context():
        actions = db.session.scalars(
            db.select(AuditEvent.action)
        ).all()

        assert "LOGIN_FAILED" in actions
        assert "LOGIN_ACCEPTED" in actions


def test_login_rate_limit(client):
    for attempt in range(5):
        response = login(
            client,
            "admin@example.test",
            "IncorrectPassword"
        )

        assert response.status_code == 200

    response = login(
        client,
        "admin@example.test",
        "IncorrectPassword"
    )

    assert response.status_code == 429


def test_case_retention_and_deletion(app, client, case_data):

    case_id = case_data["first"]
    reference = case_data["reference"]

    with app.app_context():
        case = db.session.get(SupportCase, case_id)

        case.status = "Closed"
        case.closed_at = utc_now()
        case.is_archived = True
        case.archived_at = utc_now()

        db.session.commit()

    login(client, "admin@example.test")

    data = {
        "case_id": case_id,
        "action": "delete",
        "confirmation": reference
    }

    response = post_form(
        client, "/admin/case-lifecycle", data
    )

    assert b"The retention period has not ended" in response.data

    with app.app_context():
        case = db.session.get(SupportCase, case_id)

        assert case is not None

        case.archived_at = utc_now() - timedelta(days=31)

        db.session.commit()

    response = post_form(
        client,
        "/admin/case-lifecycle",
        {**data, "confirmation": "Incorrect"}
    )

    assert b"confirmation is incorrect" in response.data

    response = post_form(
        client, "/admin/case-lifecycle", data
    )

    assert b"Case deleted successfully" in response.data

    with app.app_context():
        assert db.session.get(SupportCase, case_id) is None

        notes = db.session.scalars(
            db.select(InternalNote).where(
                InternalNote.case_id == case_id
            )
        ).all()

        assert not notes

        event = db.session.scalar(
            db.select(AuditEvent).where(
                AuditEvent.action == "CASE_DELETED",
                AuditEvent.resource_id == reference
            )
        )

        assert event is not None



def test_admin_user_creation(app, client):
    login(client, "admin@example.test")

    response = post_form(
        client,
        "/admin/users",
        {
            "full_name": "Synthetic Staff Member",
            "email": "newstaff@example.test",
            "password": TEST_PASSWORD,
            "role": "Staff"
        }
    )

    assert response.status_code == 200
    assert b"Account created successfully" in response.data

    with app.app_context():
        user = db.session.scalar(
            db.select(User).where(
                User.email == "newstaff@example.test"
            )
        )

        assert user is not None
        assert user.role == "Staff"
        assert user.password_hash != TEST_PASSWORD
        assert verify_password(
            user.password_hash, TEST_PASSWORD
        )


def test_admin_account_deactivation(app, client):
    student_client = app.test_client()

    login(student_client, "student@example.test")
    login(client, "admin@example.test")

    with app.app_context():
        student = db.session.scalar(
            db.select(User).where(
                User.email == "student@example.test"
            )
        )

        user_id = student.id

    response = post_form(
        client,
        f"/admin/users/{user_id}/edit",
        {
            "full_name": "Updated Test Student",
            "student_id": "TEST001",
            "course": "Updated Course",
            "active": "no"
        }
    )

    assert b"Account updated successfully" in response.data

    protected = student_client.get("/student/dashboard")

    assert protected.status_code == 302
    assert "/login" in protected.location

    with app.app_context():
        account = db.session.get(User, user_id)

        assert not account.is_active
        assert account.course == "Updated Course"


def test_admin_case_assignment(app, client, case_data):
    login(client, "admin@example.test")

    response = post_form(
        client,
        "/admin/cases",
        {
            "case_id": case_data["second"],
            "staff_id": case_data["staff"]
        }
    )

    assert b"Case assigned successfully" in response.data

    with app.app_context():
        case = db.session.get(
            SupportCase, case_data["second"]
        )

        assert case.assigned_staff_id == case_data["staff"]


def test_complete_case_communication(app, client, case_data):
    staff_client = app.test_client()

    login(staff_client, "staff@example.test")
    login(client, "student@example.test")

    case_id = case_data["first"]

    staff_path = f"/staff/cases/{case_id}"
    student_path = f"/student/cases/{case_id}"

    sent = post_form(
        staff_client,
        staff_path,
        {
            "action": "send_message",
            "message": "Please provide further information."
        }
    )

    assert b"Message sent successfully" in sent.data

    student_view = client.get(student_path)

    assert b"Please provide further information." in student_view.data

    response = post_form(
        client,
        student_path,
        {
            "response": "Additional synthetic information."
        }
    )

    assert b"Response submitted successfully" in response.data

    staff_view = staff_client.get(staff_path)

    assert b"Additional synthetic information." in staff_view.data

    with app.app_context():
        case = db.session.get(SupportCase, case_id)

        assert case.status == "In Progress"


def test_archive_and_restore(app, client, case_data):
    case_id = case_data["first"]

    with app.app_context():
        case = db.session.get(SupportCase, case_id)

        case.status = "Closed"
        case.closed_at = utc_now()

        db.session.commit()

    login(client, "admin@example.test")

    archived = post_form(
        client,
        "/admin/case-lifecycle",
        {
            "case_id": case_id,
            "action": "archive"
        }
    )

    assert b"Case archived successfully" in archived.data

    with app.app_context():
        case = db.session.get(SupportCase, case_id)

        assert case.is_archived
        assert case.archived_at is not None

    restored = post_form(
        client,
        "/admin/case-lifecycle",
        {
            "case_id": case_id,
            "action": "restore"
        }
    )

    assert b"Case restored successfully" in restored.data

    with app.app_context():
        case = db.session.get(SupportCase, case_id)

        assert not case.is_archived
        assert case.archived_at is None



def test_staff_status_update(app, client, case_data):
    login(client, "staff@example.test")

    case_id = case_data["first"]

    response = post_form(
        client,
        f"/staff/cases/{case_id}",
        {
            "action": "update_status",
            "status": "Awaiting Student"
        }
    )

    assert response.status_code == 200
    assert b"Case status updated successfully" in response.data

    with app.app_context():
        case = db.session.get(SupportCase, case_id)

        assert case.status == "Awaiting Student"


def test_staff_add_confidential_note(app, client, case_data):
    login(client, "staff@example.test")

    case_id = case_data["first"]
    content = "Additional synthetic confidential note."

    response = post_form(
        client,
        f"/staff/cases/{case_id}",
        {
            "action": "add_note",
            "note": content
        }
    )

    assert response.status_code == 200
    assert b"Confidential note saved" in response.data

    with app.app_context():
        notes = db.session.scalars(
            db.select(InternalNote).where(
                InternalNote.case_id == case_id
            )
        ).all()

        assert any(
            decrypt_text(note.content_encrypted) == content
            and note.content_encrypted != content
            for note in notes
        )


def test_invalid_status_transition(app, client, case_data):
    login(client, "staff@example.test")

    case_id = case_data["first"]

    response = post_form(
        client,
        f"/staff/cases/{case_id}",
        {
            "action": "update_status",
            "status": "New"
        }
    )

    assert b"Invalid status transition" in response.data

    with app.app_context():
        case = db.session.get(SupportCase, case_id)

        assert case.status == "In Progress"
