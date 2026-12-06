
# Student Support Case Management System

## Project Overview

The Student Support Case Management System is a
security focused web application developed for
COM7033 – Secure Software Development at
Leeds Trinity University.

The application centralises student support requests,
case allocation, confidential staff notes and
communication between students and support staff.

The project follows a Secure Software Development
Lifecycle (SSDLC), incorporating security requirements,
threat modelling, implementation, verification and
critical evaluation.

## Core Functionality

### Students

- Submit support requests.
- View and track their own cases.
- Read messages from support staff.
- Respond to requests for additional information.

### Support Staff

- Access assigned support cases.
- Update case statuses.
- Communicate with students.
- Create confidential internal notes.

### Administrators

- Create and update user accounts.
- Activate and deactivate accounts.
- Allocate support cases.
- Archive and restore closed cases.
- Delete eligible archived records.
- Review security audit events.

## Security Architecture

The application incorporates:

- Argon2id password hashing.
- Fernet authenticated encryption.
- Role-based access control.
- Object-level authorisation.
- Cross-site request forgery protection.
- Login rate limiting.
- Server-side input validation.
- Parameterised database operations.
- Security response headers.
- Session invalidation.
- Restricted audit logging.
- Database foreign key enforcement.
- External secret configuration.

## Technology Stack

- Python
- Flask
- SQLAlchemy
- SQLite
- Flask-Login
- Flask-WTF
- Flask-Limiter
- Argon2
- Cryptography
- HTML and CSS
- Pytest
- Bandit
- pip-audit
- Waitress

## Database Architecture

Three logically separated SQLite databases are used:

- identity.db: user identities and authentication.
- cases.db: support requests, communications and notes.
- audit.db: security and operational audit events.

Sensitive database files and application secrets are
excluded from version control.

## Installation and Deployment

See [Deployment Guide](docs/deployment-guide.md)
for installation, configuration, database initialisation
and application startup instructions.

## Testing

Automated tests can be executed using:

    python -m pytest tests -v --cov=app

Static security analysis:

    python -m bandit -r app

Dependency vulnerability assessment:

    python -m pip_audit -r requirements.txt

Recorded testing evidence is available in
the docs/evidence directory.

## Project Documentation

- [Requirements](docs/requirements.md)
- [Project Plan](docs/project-plan.md)
- [Risk Assessment](docs/risk-assessment.md)
- [STRIDE Threat Model](docs/threat-model.md)
- [System Design](docs/system-design.md)
- [Architecture Diagrams](docs/diagrams/)
- [Test Plan](docs/test-plan.md)
- [Deployment Guide](docs/deployment-guide.md)
- [Critical Evaluation](docs/evaluation.md)
- [AI Use Statement](docs/ai-use-statement.md)

## Ethical Considerations

The application is intended as an academic prototype.
Only synthetic data should be used for demonstrations
and assessment testing.

The system is not approved for processing real
university student records.

## Known Limitations

SQLite introduces concurrency limitations.

In-memory rate limiting is unsuitable for distributed
production environments.

Separate database files do not provide complete
security isolation or guaranteed atomic cross-database
transactions.

Production deployment would require additional
infrastructure, operational controls and independent
security assessment.
