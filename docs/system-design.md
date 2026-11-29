
# System Design Specification

**Project:** Student Support Case Management System
**Module:** COM7033 – Secure Software Development
**Design version:** 1.0

## 1. Design Objectives

The proposed architecture prioritises confidentiality,
integrity, availability, maintainability and usability.

Security is integrated into the application architecture
rather than treated as an additional feature.

The design follows the principles of least privilege,
defence in depth, separation of concerns, secure defaults
and server-side enforcement of access restrictions.

## 2. Architectural Approach

The application will adopt a modular, layered architecture
using Python and Flask.

| Layer | Responsibility |
|---|---|
| Presentation | HTML templates, forms, navigation and dashboards |
| Application | Flask routes and request handling |
| Business logic | Case workflows, validation and access policies |
| Security | Authentication, authorisation, encryption and auditing |
| Persistence | Database models and controlled data access |

Separation of concerns improves maintainability,
testability and the ability to modify individual components
without unnecessarily affecting the wider application.

Flask Blueprints will organise routes according to
authentication, student, staff and administrative functions.

An application factory will support configuration management
and isolated testing environments.

## 3. Technology Selection and Justification

| Technology | Purpose | Justification |
|---|---|---|
| Python | Backend development | Readability and established security libraries |
| Flask | Web framework | Lightweight and modular architecture |
| SQLite | Persistent storage | Portable and reproducible academic deployment |
| SQLAlchemy | Database operations | Structured models and parameterised queries |
| Flask-Login | Authentication sessions | Established session management framework |
| Flask-WTF | Form security | Server-side validation and CSRF protection |
| Argon2id | Password hashing | Memory-hard password protection |
| Fernet | Field-level encryption | Authenticated symmetric encryption |
| Flask-Limiter | Request rate limiting | Reduces automated authentication abuse |
| Pytest | Automated testing | Repeatable functional and security verification |
| Playwright | End-to-end testing | Browser-level workflow verification |
| GitHub | Version control | Traceable iterative development |

SQLite is appropriate for the initial academic prototype
because it simplifies installation, testing and portability.

However, its concurrent write limitations make PostgreSQL
a potential alternative for a larger institutional deployment.

Technology choices remain subject to dependency compatibility
and implementation testing.

## 4. Database Architecture

Three logically separated SQLite databases are proposed.

### 4.1 Identity Database

Filename: identity.db

Stores user identities, authentication information,
account status and role assignments.

### 4.2 Case Management Database

Filename: cases.db

Stores support requests, case responses, confidential
staff notes and case lifecycle information.

### 4.3 Audit Database

Filename: audit.db

Stores security-relevant events and operational activity.

Database separation reduces unnecessary coupling between
identity, case management and auditing responsibilities.

However, these databases operate within the same application
environment and therefore do not provide complete security
isolation.

## 5. Data Model

### 5.1 User

| Attribute | Data type | Constraint |
|---|---|---|
| id | Integer | Primary key |
| student_id | String | Unique; nullable for non-students |
| full_name | String | Required |
| email | String | Unique; required |
| course | String | Required for students |
| password_hash | String | Required |
| role | String | Student, Staff or Administrator |
| is_active | Boolean | Required |
| session_version | Integer | Session invalidation control |
| created_at | DateTime | System generated |
| updated_at | DateTime | System generated |

### 5.2 Support Case

| Attribute | Data type | Constraint |
|---|---|---|
| id | Integer | Primary key |
| reference | String | Unique case reference |
| student_id | Integer | Logical reference to User.id |
| category | String | Approved support category |
| description_encrypted | Text | Required; encrypted |
| status | String | Approved case status |
| assigned_staff_id | Integer | Nullable logical user reference |
| is_archived | Boolean | Default false |
| created_at | DateTime | System generated |
| updated_at | DateTime | System generated |
| closed_at | DateTime | Nullable |
| archived_at | DateTime | Nullable |

### 5.3 Case Response

| Attribute | Data type | Constraint |
|---|---|---|
| id | Integer | Primary key |
| case_id | Integer | Foreign key to Support Case |
| author_id | Integer | Logical user reference |
| content_encrypted | Text | Required; encrypted |
| created_at | DateTime | System generated |

### 5.4 Internal Note

| Attribute | Data type | Constraint |
|---|---|---|
| id | Integer | Primary key |
| case_id | Integer | Foreign key to Support Case |
| staff_id | Integer | Logical user reference |
| content_encrypted | Text | Required; encrypted |
| created_at | DateTime | System generated |

### 5.5 Audit Event

| Attribute | Data type | Constraint |
|---|---|---|
| id | Integer | Primary key |
| actor_id | Integer | Nullable logical user reference |
| action | String | Required |
| resource_type | String | Required |
| resource_id | String | Nullable |
| outcome | String | Success or failure |
| created_at | DateTime | System generated |

Audit records shall not contain passwords, authentication
tokens, encryption keys or confidential case descriptions.

## 6. Data Integrity

Database constraints, input validation and controlled
business operations will protect record integrity.

Relationships within the case database shall use foreign
key constraints.

References between separate databases shall be validated
through application-level integrity checks because SQLite
does not provide ordinary foreign key enforcement across
independent database files.

Transactions shall protect related operations within each
database.

Cross-database consistency failures shall be explicitly
handled and assessed during verification.

## 7. Authentication Design

Users shall authenticate using an email address and password.

Passwords shall be stored using salted Argon2id hashes.

Successful authentication establishes a session through
Flask-Login.

Protected requests shall verify the account's active status
and session validity.

Account deactivation and security-sensitive account changes
shall invalidate previously issued sessions.

Authentication failures shall return generic error messages
to reduce account enumeration risks.

## 8. Authorisation Design

Authorisation shall combine role-based access control
with object-level access restrictions.

Students shall access only their own support cases.

Staff shall access only cases assigned to them.

Administrators shall manage users, case allocation,
case lifecycle operations and audit oversight.

Administrative privileges shall not automatically grant
access to confidential staff notes.

All authorisation checks shall occur on the server.

## 9. Encryption Design

Sensitive case descriptions, responses and internal notes
shall be protected using Fernet authenticated encryption.

Encryption keys shall be loaded from secure external
configuration and excluded from version control.

Password hashing and reversible data encryption serve
different purposes and shall not be used interchangeably.

Field-level encryption protects selected stored information
but does not protect against complete compromise of the
running application and its encryption keys.

Key rotation, protected backups and recovery arrangements
must be considered before production deployment.

## 10. Audit Design

The audit mechanism shall record security-relevant events,
including authentication outcomes, account management,
case creation, status changes, assignments, archiving
and deletion.

Each event shall contain an action, actor identifier where
available, timestamp, affected resource and outcome.

The application shall not expose functionality for ordinary
users or administrators to modify existing audit events.

Application-level restrictions do not guarantee immutable
audit storage against operating-system-level compromise.

## 11. Trust Boundaries

| Boundary | Description | Proposed controls |
|---|---|---|
| TB-01 | Browser to application | HTTPS, authentication, CSRF and validation |
| TB-02 | Route handlers to business logic | RBAC and object-level authorisation |
| TB-03 | Application to storage | Encryption, parameterised queries and constraints |
| TB-04 | Business operations to audit storage | Controlled audit writing and restricted access |
| TB-05 | Application to secret configuration | External secrets and restricted file permissions |

Internal trust boundaries are logical design boundaries
rather than independent network security perimeters.

## 12. User Interface Design

The interface will provide:

- A consistent authentication page.
- A student dashboard for submitting and tracking cases.
- A staff dashboard for managing assigned cases.
- An administrator dashboard for operational oversight.
- Accessible forms with descriptive labels.
- Clear validation feedback and status indicators.
- Responsive layouts for desktop and mobile devices.

Confidential information shall not be embedded in pages
returned to unauthorised users.

## 13. Design Trade-offs

| Decision | Benefit | Limitation |
|---|---|---|
| SQLite | Simple and portable | Limited concurrent writing |
| Separate databases | Logical separation | Cross-database consistency complexity |
| Field-level encryption | Protects sensitive stored content | Limits direct searching of encrypted fields |
| Argon2id hashing | Resistance to password cracking | Increased authentication resource consumption |
| Strict RBAC | Reduces unnecessary disclosure | May restrict exceptional support workflows |
| Rate limiting | Reduces automated abuse | May inconvenience legitimate users |
| Audit logging | Improves accountability | Additional storage and privacy responsibilities |

## 14. Design Verification

The proposed design shall be evaluated against the
requirements specification, risk assessment and STRIDE
threat model.

Implementation deviations shall be documented and
justified.

No security control shall be considered effective until
supported by appropriate verification evidence.
