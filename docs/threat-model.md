
# STRIDE Threat Model

## 1. Scope and Purpose

Threat modelling is conducted during the design stage
to identify potential security weaknesses before
implementation.

The STRIDE framework is applied to user interactions,
application processes, data flows and storage components
within the Student Support Case Management System.

## 2. Assets Requiring Protection

| ID | Asset | Primary security concern |
|---|---|---|
| A-01 | User credentials | Confidentiality |
| A-02 | Student identities | Confidentiality and integrity |
| A-03 | Support case records | Confidentiality, integrity and availability |
| A-04 | Internal staff notes | Confidentiality |
| A-05 | Authentication sessions | Confidentiality and integrity |
| A-06 | Audit records | Integrity and accountability |
| A-07 | Encryption keys | Confidentiality |
| A-08 | Application infrastructure | Availability and integrity |

## 3. Threat Actors

Potential threat actors include:

- Unauthenticated external attackers.
- Authenticated students attempting to access other records.
- Staff attempting to exceed assigned responsibilities.
- Compromised administrator accounts.
- Malicious or careless privileged insiders.

Legitimate users may also cause accidental data disclosure
or record corruption through inappropriate actions.

## 4. Trust Boundaries

| ID | Trust boundary | Security controls |
|---|---|---|
| TB-01 | User browser to Flask application | HTTPS in deployment, authentication, CSRF protection and input validation |
| TB-02 | Route handlers to business operations | Server-side role and object-level authorisation |
| TB-03 | Application to database storage | Parameterised queries, constraints and encryption |
| TB-04 | Operational functionality to audit storage | Restricted access and controlled audit-writing operations |
| TB-05 | Application to secret configuration | Environment-based secrets and restricted access |

The browser is considered untrusted. Client-side controls
shall not replace server-side validation and authorisation.

Internal boundaries represent logical separation within
the application and do not independently provide process-level
or network-level isolation.

## 5. STRIDE Threat Analysis

| ID | STRIDE category | Threat scenario | Risk | Mitigation | Requirement |
|---|---|---|---|---|---|
| TH-01 | Spoofing | Attacker attempts to guess a user's password | R-01 | Argon2id hashing and login rate limiting | SR-02, SR-11 |
| TH-02 | Spoofing | Attacker attempts to misuse an authenticated session | R-01 | Secure cookies, expiry and session validation | SR-10 |
| TH-03 | Tampering | Malicious input attempts to modify database queries | R-04 | Parameterised queries and validation | SR-06, SR-07 |
| TH-04 | Tampering | Forged browser requests attempt unauthorised changes | R-06 | CSRF tokens | SR-09 |
| TH-05 | Tampering | User submits an invalid case status transition | R-08 | Server-side transition validation | SR-22 |
| TH-06 | Repudiation | Staff member denies modifying a case | R-08 | Timestamped audit events with actor identifiers | SR-12 |
| TH-07 | Repudiation | Privileged user attempts to conceal activity | R-11 | Restricted audit access and integrity protection | SR-23 |
| TH-08 | Information Disclosure | Student attempts to retrieve another student's case | R-02 | Object-level authorisation | SR-04 |
| TH-09 | Information Disclosure | Internal notes are exposed to unauthorised users | R-10 | Staff-only access and encryption | SR-05, SR-19 |
| TH-10 | Information Disclosure | Attacker obtains stored case data | R-03 | Field-level encryption and key protection | SR-05, SR-13 |
| TH-11 | Information Disclosure | Application errors expose internal information | R-13 | Secure error handling | SR-15 |
| TH-12 | Information Disclosure | Malicious script accesses sensitive browser content | R-05 | Output escaping and security headers | SR-08, SR-14 |
| TH-13 | Denial of Service | Excessive authentication requests consume resources | R-12 | Rate limiting | SR-11 |
| TH-14 | Denial of Service | Oversized requests exhaust application resources | R-12 | Request-size limits | SR-24 |
| TH-15 | Denial of Service | Database corruption interrupts support operations | R-09 | Tested backup and recovery procedures | SR-21 |
| TH-16 | Elevation of Privilege | Student attempts to access an administrator endpoint | R-07 | Server-side RBAC | SR-03 |
| TH-17 | Elevation of Privilege | Staff member accesses an unassigned case | R-02 | Assignment and ownership verification | SR-04 |
| TH-18 | Elevation of Privilege | Deactivated user continues using an existing session | R-07 | Account status verification | SR-16 |
| TH-19 | Tampering | Unauthorised archiving or deletion of records | R-17 | Permission, eligibility and audit checks | SR-17 |
| TH-20 | Tampering | Partial failure leaves case and audit databases inconsistent | R-18 | Failure handling and reconciliation checks | SR-12, SR-23 |

## 6. Security Verification Strategy

Identified threats shall be linked to test cases within
the application test plan.

Verification will include:

- Invalid authentication and session tests.
- Cross-account access attempts.
- Unauthorised administrator endpoint requests.
- Invalid case status transitions.
- SQL injection resistance testing.
- Cross-site scripting resistance testing.
- CSRF token validation.
- Confidential note isolation testing.
- Encryption verification against stored data.
- Audit access and integrity testing.
- Request-size and rate-limit testing.
- Backup and restoration testing.
- Cross-database failure handling.

All security testing shall be performed against the
authorised local application using synthetic data.

## 7. Threat Model Limitations

STRIDE provides a structured approach to identifying
security threats but does not guarantee that every
possible attack has been discovered.

The effectiveness of the proposed controls will depend
on their implementation, deployment configuration and
operational management.

Field-level encryption does not protect information
from an attacker who controls both the running
application and its encryption keys.

Logical database separation does not independently
prevent a compromised application from accessing
multiple databases.

Residual risks will be reviewed in the final evaluation.

## 8. Threat Model Maintenance

The threat model shall be updated when significant
changes are made to application architecture, data flows,
dependencies or access control requirements.
