
from flask import Blueprint, render_template
from flask_login import current_user

from app.services.permissions import role_required


dashboard = Blueprint("dashboard", __name__)


@dashboard.get("/student/dashboard")
@role_required("Student")
def student():
    """Display the student dashboard."""
    return render_template(
        "dashboard.html",
        title="Student Dashboard",
        user=current_user
    )


@dashboard.get("/staff/dashboard")
@role_required("Staff")
def staff():
    """Display the support staff dashboard."""
    return render_template(
        "dashboard.html",
        title="Staff Dashboard",
        user=current_user
    )


@dashboard.get("/admin/dashboard")
@role_required("Administrator")
def admin():
    """Display the administrator dashboard."""
    return render_template(
        "dashboard.html",
        title="Administrator Dashboard",
        user=current_user
    )
