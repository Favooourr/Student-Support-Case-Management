
from flask import Flask


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)

    @app.get("/")
    def index():
        return "Student Support Case Management System"

    return app
