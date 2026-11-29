
# Project Plan

**Project:** Student Support Case Management System
**Module:** COM7033 – Secure Software Development
**Development approach:** Secure Software Development Lifecycle
**Submission deadline:** 7 December 2026

## 1. Project Aim

To develop a secure, reliable and maintainable web application
that centralises student support requests while protecting
sensitive information and improving operational accountability.

## 2. Development Methodology

The project will follow an iterative Secure Software Development
Lifecycle (SSDLC). Security considerations will be incorporated
throughout requirements analysis, design, implementation,
testing, deployment and maintenance.

Development will be divided into manageable increments, allowing
individual components to be implemented, tested and refined
before integration.

## 3. Project Milestones

| Milestone | Planned deliverable | Completion criteria |
|---|---|---|
| M1 | Requirements specification | Functional, security and ethical requirements documented |
| M2 | Planning and risk assessment | Risks identified, assessed and prioritised |
| M3 | Secure system design | Architecture, UML, DFD and trust boundaries documented |
| M4 | Application foundation | Flask application and database infrastructure operational |
| M5 | Authentication | Login, logout and account protection verified |
| M6 | Business functionality | Student, staff and administrator workflows operational |
| M7 | Security implementation | Identified security controls implemented and tested |
| M8 | Interface development | Responsive and accessible user interface |
| M9 | Verification | Unit, integration, security and end-to-end testing completed |
| M10 | Deployment | Reproducible installation and secure configuration documented |
| M11 | Evaluation | Residual risks, limitations and trade-offs critically evaluated |
| M12 | Submission | GitHub repository and ZIP artefact independently checked |

## 4. Project Resources

| Resource | Purpose |
|---|---|
| Python | Application programming |
| Flask | Web application framework |
| SQLite | Persistent data storage |
| SQLAlchemy | Database interaction and modelling |
| Visual Studio Code | Development environment |
| Git and GitHub | Version control and development history |
| HTML, CSS and JavaScript | User interface development |
| Pytest | Automated application testing |
| Playwright | Browser-based end-to-end testing |
| Bandit | Static security analysis |
| pip-audit | Dependency vulnerability assessment |

The selected technologies remain subject to compatibility
testing and evaluation during implementation.

## 5. Version Control Strategy

The main branch will represent the integrated project.

Development will take place through focused branches, including:

- docs/requirements
- feature/application-foundation
- feature/authentication
- feature/case-management
- feature/administration
- feature/security-hardening
- test/application-verification
- docs/final-evaluation

Commits will describe genuine development activities.
Changes will be reviewed and tested before integration
into the main branch.

Credentials, encryption keys, virtual environments and
generated databases shall be excluded from version control.

## 6. Quality Assurance Strategy

Quality assurance will include:

- Requirements traceability.
- Incremental functionality testing.
- Security-focused code review.
- Automated unit and integration testing.
- Browser-based end-to-end testing.
- Dependency vulnerability assessment.
- Verification of access control boundaries.
- Documentation and reproducibility checks.

## 7. Change Management

Changes to functional or security requirements shall be
documented alongside their justification, affected components,
associated risks and verification requirements.

## 8. Project Success Criteria

Project success will be evaluated against the assessment
requirements, functional acceptance criteria, security testing
outcomes and the completeness of SSDLC documentation.

Milestone completion will be recorded only when supported
by actual implementation or verification evidence.
