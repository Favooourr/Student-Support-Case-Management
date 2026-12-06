
# Software Test Plan and Verification Report

**Project:** Student Support Case Management System
**Module:** COM7033 – Secure Software Development
**Version:** 1.0

## 1. Testing Objectives

Testing evaluates whether the application satisfies
its business, functional and security requirements.

Particular attention is given to confidentiality,
integrity, availability, access control, accountability
and the protection of sensitive student information.

## 2. Testing Strategy

The verification strategy combines:

- Unit testing of cryptographic functions.
- Integration testing of Flask routes and databases.
- Manual browser-based end-to-end testing.
- Negative testing of unauthorised operations.
- Static application security analysis using Bandit.
- Dependency vulnerability analysis using pip-audit.
- Code coverage measurement using pytest-cov.

## 3. Testing Environment

The application is developed using Python, Flask
and three logically separated SQLite databases.

Automated tests use isolated in-memory databases
and synthetic user accounts.

This separation prevents automated tests from
modifying existing application records.

No real student support information should be used
during testing.

## 4. Acceptance Criteria

The system should:

- Authenticate valid users and reject invalid credentials.
- Prevent unauthorised access to protected resources.
- Restrict students to their own support cases.
- Restrict staff to their assigned cases.
- Prevent student access to confidential staff notes.
- Encrypt confidential information before storage.
- Enforce permitted case status transitions.
- Protect state-changing operations against CSRF.
- Record relevant security and operational events.
- Enforce archive retention restrictions.
- Reject invalid or unauthorised deletion requests.

## 5. Automated Test Catalogue

| Test ID | Test function | Expected result |
|---|---|---|
| T01 | test_unauthenticated_access | Redirect to login |
| T02 | test_valid_login | Correct dashboard displayed |
| T03 | test_invalid_password | Credentials rejected |
| T04 | test_csrf_protection | HTTP 400 |
| T05 | test_administrator_role_restriction | HTTP 403 |
| T06 | test_student_cannot_access_audit | HTTP 403 |
| T07 | test_security_headers | Required headers present |
| T08 | test_foreign_key_enforcement | Foreign keys enabled |
| T09 | test_password_hashing | Salted hashes and valid verification |
| T10 | test_encryption | Successful encryption and decryption |
| T11 | test_student_case_ownership | Own case allowed; other case denied |
| T12 | test_confidential_note_isolation | Staff notes not disclosed |
| T13 | test_staff_assignment_restriction | Unassigned case denied |
| T14 | test_case_creation_encrypted | Encrypted storage and audit event |
| T15 | test_authentication_audit | Authentication events recorded |
| T16 | test_login_rate_limit | Excessive login attempts rejected |
| T17 | test_case_retention_and_deletion | Retention enforced; eligible deletion permitted |
| T18 | test_admin_user_creation | Secure account creation |
| T19 | test_admin_account_deactivation | Account and session revocation |
| T20 | test_admin_case_assignment | Correct staff allocation |
| T21 | test_complete_case_communication | Successful two-way communication |
| T22 | test_archive_and_restore | Correct record lifecycle management |
| T23 | test_staff_status_update | Authorised status update |
| T24 | test_staff_add_confidential_note | Encrypted confidential note storage |
| T25 | test_invalid_status_transition | Invalid transition rejected |

Actual outcomes must be established from the
recorded pytest execution report.

## 6. End-to-End Business Workflow Tests

| Test ID | Scenario | Expected result |
|---|---|---|
| E01 | Administrator creates student and staff accounts | Accounts available |
| E02 | Student submits support request | Request stored successfully |
| E03 | Administrator allocates request | Correct staff assignment |
| E04 | Staff opens assigned request | Authorised content displayed |
| E05 | Staff updates case status | Student sees updated status |
| E06 | Staff sends message | Student receives message |
| E07 | Student responds | Staff receives response |
| E08 | Staff adds confidential note | Note remains staff-only |
| E09 | Administrator deactivates account | Authentication rejected |
| E10 | Administrator archives closed case | Removed from active lists |
| E11 | Administrator restores archived case | Closed record restored |
| E12 | Administrator reviews audit logs | Relevant events displayed |
| E13 | Local Waitress deployment | Application accessible |

Record observed outcomes separately from expected
results. Retain appropriate anonymised evidence.

## 7. STRIDE-Based Security Verification

| Threat | Implemented mitigation | Related tests |
|---|---|---|
| Spoofing | Authentication, password hashing and session controls | T01-T03, T09 |
| Tampering | CSRF protection, validation and database constraints | T04, T08, T17 |
| Repudiation | Restricted audit logging | T14, T15, E12 |
| Information Disclosure | Encryption, ownership and assignment checks | T10-T14 |
| Denial of Service | Login rate limiting and request size restriction | T16 |
| Elevation of Privilege | Role-based and object-level authorisation | T05, T06, T11, T13 |

These tests provide partial evidence of mitigation.
They do not establish complete elimination of threats.

## 8. Static Security Analysis

Bandit is used to identify potential weaknesses
within the Python application source code.

Findings must be assessed according to severity,
confidence, exploitability and application context.

Evidence: evidence/bandit-report.json

## 9. Dependency Vulnerability Assessment

pip-audit is used to identify known vulnerabilities
associated with application dependencies.

The absence of reported vulnerabilities does not
guarantee the absence of unknown vulnerabilities.

Evidence: evidence/dependency-audit.json

## 10. Code Coverage

Code coverage identifies which application code
was exercised during automated testing.

Coverage alone does not establish correctness
or security effectiveness.

Evidence: evidence/test-results.txt

## 11. Results Summary

- Automated tests collected: [25]
- Tests passed: [25]
- Tests failed: [0]
- Code coverage: [83%]
- Bandit findings: [0]
- Dependency vulnerabilities: [0]

## 12. Residual Testing Limitations

Further verification should consider concurrent
requests, cross-database transaction failures,
session revocation, backup recovery, distributed
rate limiting and production deployment controls.

## 13. Conclusion

The final conclusions must be based on observed
test results, documented failures and the remaining
risks identified during verification.
