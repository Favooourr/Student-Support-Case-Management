
# Deployment and Installation Guide

## 1. Purpose

This document provides reproducible instructions for
installing, configuring and running the Student Support
Case Management System.

## 2. Prerequisites

- Python 3.14.8 (development environment)
- Git
- A modern web browser
- Internet access for dependency installation
- Access to the project repository

## 3. Virtual Environment

From the project root, execute:

    python -m venv .venv

For Windows Command Prompt:

    .venv\Scripts\activate.bat

Install the required dependencies:

    python -m pip install -r requirements.txt

Verify dependency consistency:

    python -m pip check

## 4. Secret Configuration

The application requires a private .env file containing:

- SECRET_KEY
- ENCRYPTION_KEY
- APP_ENV

Generate unique cryptographically secure keys for each
installation.

Secrets must not be committed to GitHub, included in
submission archives or disclosed in screenshots.

Existing encryption keys must be preserved securely
to maintain access to previously encrypted records.

For local HTTP development, APP_ENV is set to development.

## 5. Database Initialisation

Execute:

    python -m flask --app app init-db

The application creates three SQLite databases within
the instance directory.

## 6. Administrator Provisioning

Execute:

    python -m flask --app app create-admin

Enter and confirm a unique password containing
12–128 characters.

The initial administrator email is:

    admin@example.test

No default plaintext password is distributed.

Additional student and staff accounts can be created
through the administrator interface.

## 7. Local Development

Execute:

    python -m flask --app app run

Access the application at:

    http://127.0.0.1:5000

The Flask development server is intended only
for local development and testing.

## 8. WSGI Server

For a local demonstration using Waitress, execute:

    waitress-serve --listen=127.0.0.1:8000 --call app:create_app

Access the application at:

    http://127.0.0.1:8000

Waitress provides a WSGI serving environment but does
not independently establish HTTPS.

An institutional production deployment would require
HTTPS termination, secure proxy configuration,
restricted network access and production secrets.

## 9. Verification

Execute:

    python -m pytest tests -v --cov=app

Conduct static security analysis:

    python -m bandit -r app

Check dependency vulnerabilities:

    python -m pip_audit -r requirements.txt

Review the results before accepting the deployment.

## 10. Backup and Recovery

Database backups must be protected from unauthorised
access.

For this prototype, application writes should be stopped
before creating a coordinated backup of the databases.

Encryption keys must be backed up separately using
appropriate access restrictions.

Recovery procedures must be verified using isolated
synthetic test data.

## 11. Maintenance

- Review dependency vulnerabilities regularly.
- Monitor security audit events.
- Review account permissions.
- Test backup restoration.
- Maintain retention controls.
- Review security configuration after changes.

## 12. Deployment Limitations

This application is an academic prototype and has not
undergone independent production security accreditation.

Production deployment requires further assessment of
database scalability, audit integrity, distributed rate
limiting, monitoring, disaster recovery and operational
security.
