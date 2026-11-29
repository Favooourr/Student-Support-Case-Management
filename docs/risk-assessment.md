
# Project Risk Assessment

## 1. Purpose

This assessment identifies risks associated with the
development and operation of the Student Support Case
Management System.

Risks are evaluated according to their potential impact
on confidentiality, integrity, availability, project
delivery and stakeholder confidence.

## 2. Risk Assessment Methodology

Risk score = Likelihood x Impact

Likelihood:

1. Rare
2. Unlikely
3. Possible
4. Likely
5. Almost certain

Impact:

1. Negligible
2. Minor
3. Moderate
4. Major
5. Severe

Risk classification:

- 1-4: Low
- 5-9: Medium
- 10-16: High
- 17-25: Critical

The initial scores represent qualitative design-stage
estimates before the proposed controls are implemented.

## 3. Risk Register

| ID | Identified risk | L | I | Score | Proposed mitigation |
|---|---|---|---|---|---|
| R-01 | Account compromise | 4 | 5 | 20 | Password hashing, rate limiting and secure sessions |
| R-02 | Unauthorised access to student cases | 4 | 5 | 20 | RBAC and object-level authorisation |
| R-03 | Database information disclosure | 3 | 5 | 15 | Field-level encryption and restricted storage |
| R-04 | SQL injection | 3 | 5 | 15 | Parameterised database operations |
| R-05 | Cross-site scripting | 3 | 4 | 12 | Output escaping and security headers |
| R-06 | Cross-site request forgery | 3 | 4 | 12 | CSRF protection |
| R-07 | Privilege escalation | 3 | 5 | 15 | Server-side permission checks |
| R-08 | Unauthorised record modification | 3 | 5 | 15 | Validation, authorisation and auditing |
| R-09 | Loss or corruption of records | 3 | 5 | 15 | Transactions, constraints and tested backups |
| R-10 | Unauthorised disclosure of staff notes | 4 | 5 | 20 | Staff-only access and encryption |
| R-11 | Audit log manipulation | 3 | 4 | 12 | Restricted audit access and integrity controls |
| R-12 | Resource exhaustion | 3 | 4 | 12 | Rate limiting and request-size restrictions |
| R-13 | Exposure of application secrets | 3 | 5 | 15 | Environment variables and Git exclusions |
| R-14 | Vulnerable third-party dependencies | 3 | 4 | 12 | Dependency auditing and maintenance |
| R-15 | Incomplete project delivery | 4 | 4 | 16 | Prioritised milestones and incremental testing |
| R-16 | Accidental use of real student data | 2 | 5 | 10 | Exclusively synthetic development data |
| R-17 | Inappropriate retention or deletion | 3 | 4 | 12 | Controlled lifecycle and deletion rules |
| R-18 | Inconsistent updates across separate databases | 3 | 4 | 12 | Failure handling and reconciliation checks |

## 4. Risk Treatment Strategy

Critical and high risks shall receive priority during
system design, implementation and security verification.

Risk treatment approaches include:

- Mitigation through technical security controls.
- Avoidance through exclusion of unnecessary functionality.
- Acceptance of justified residual risks with documented
  limitations and compensating controls.

## 5. Residual Risk Assessment

Residual risks shall be reassessed following implementation
and testing.

A reduction in risk shall not be claimed solely because
a security control has been implemented. Its effectiveness
must be supported by verification evidence.

The final assessment will consider limitations involving
privileged insiders, encryption key compromise, database
concurrency, service availability and operational security.

## 6. Risk Monitoring

Risks shall be reviewed during design, implementation,
testing and final evaluation.

Newly discovered risks and implementation limitations shall
be added to the register with appropriate treatment decisions.
