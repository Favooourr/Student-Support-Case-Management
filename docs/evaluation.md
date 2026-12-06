# Critical Evaluation and Maintenance Report

**Project:** Student Support Case Management System  
**Module:** COM7033 – Secure Software Development  
**Assessment:** Software Artefact  
**Version:** 1.0

## 1. Introduction

The Student Support Case Management System was developed to address the limitations of traditional email and spreadsheet-based approaches to managing university support requests. Such approaches can contribute to inconsistent record management, inappropriate access to sensitive information and limited accountability.

The application adopts a security-focused approach throughout the Secure Software Development Lifecycle (SSDLC), integrating requirements analysis, risk assessment, STRIDE threat modelling, system design, implementation and verification.

This evaluation critically examines the effectiveness of the implemented solution, the rationale behind its architectural and security decisions, and the limitations that must be addressed before deployment within a real institutional environment.

## 2. Evaluation of Business Objectives

The application provides a centralised environment in which students, support staff and administrators perform distinct responsibilities.

Students can submit support requests, monitor their progress and communicate with support staff. Staff can manage assigned cases, update their statuses and maintain confidential internal notes. Administrators can manage accounts, allocate cases, oversee record retention and review security audit events.

Compared with decentralised email and spreadsheet workflows, this approach provides more structured case management and clearer accountability. Unique case references and controlled status transitions support the consistent monitoring of support requests.

However, the effectiveness of the application within an operational university environment has not been established through real-world user acceptance testing. Consequently, improvements in administrative efficiency and student satisfaction remain anticipated benefits rather than empirically demonstrated outcomes.

## 3. Evaluation of Security Controls

### 3.1 Authentication and Password Protection

Argon2id was selected to protect stored user passwords. Unlike plaintext storage or general-purpose hashing algorithms, Argon2id is specifically designed for password hashing and introduces computational and memory costs that increase resistance to offline password-guessing attacks.

The use of an established cryptographic library also reduces the risks associated with developing custom password protection mechanisms.

Nevertheless, stronger password hashing introduces a performance trade-off because authentication requires additional computational resources. Under heavy concurrent usage, repeated authentication attempts could affect application responsiveness.

Login rate limiting partially mitigates this risk. However, production deployment would benefit from performance benchmarking, distributed rate limiting and multi-factor authentication, particularly for privileged administrator accounts.

### 3.2 Authorisation and Least Privilege

The application implements role-based access control to distinguish between student, staff and administrator permissions. Object-level authorisation provides an additional layer of protection by restricting students to their own support cases and staff to their assigned cases.

This distinction is important because role-based authorisation alone does not prevent users from accessing records belonging to other users within the same role.

During manual development testing, an administrator's attempt to access the student dashboard returned an HTTP 403 Forbidden response, demonstrating that access restrictions are enforced on the server rather than solely through interface visibility.

Although these controls reduce the risk of privilege escalation and unauthorised disclosure, their effectiveness depends on consistent implementation across every protected endpoint.

Future development should incorporate systematic authorisation regression testing and more granular permissions where institutional responsibilities require them.

### 3.3 Encryption and Confidentiality

Fernet authenticated encryption is used to protect confidential support request descriptions, case communications and internal staff notes before database storage.

This approach addresses the information disclosure threats identified during STRIDE analysis. If an unauthorised individual obtains a copy of the case database without the encryption key, encrypted fields are not directly readable.

Encryption and decryption operations are centralised within a reusable security service, supporting maintainability and reducing duplication.

However, encryption introduces significant key-management responsibilities. Compromise of the encryption key could expose protected information, while its loss could make encrypted records permanently inaccessible.

Additionally, encryption does not protect information after authorised decryption within the application.

A production implementation should therefore adopt managed secret storage, controlled key rotation, secure backup procedures and appropriate monitoring of access to decrypted information.

### 3.4 Session Management and CSRF Protection

Flask-Login and Flask-WTF were integrated to provide authentication session management and protection against cross-site request forgery.

Session invalidation through account status and session-version checks is intended to prevent deactivated accounts from retaining access through previously established sessions.

During development, a missing CSRF session token resulted in an HTTP 400 response. Establishing a fresh browser session resolved the immediate problem without disabling the security control.

This experience highlighted the importance of balancing security enforcement with understandable error messages and effective session handling.

Although these mechanisms improve protection, secure production session management remains dependent on HTTPS, appropriate cookie configuration and protection of application signing keys.

### 3.5 Security Headers and Input Validation

Security response headers were incorporated as defence-in-depth mechanisms against common browser-based attacks.

The Content Security Policy restricts resource loading, while additional headers address framing, content-type interpretation and referrer disclosure.

Server-side input validation and SQLAlchemy database operations further reduce risks arising from malformed input and unsafe query construction.

Nevertheless, these measures should not be interpreted as eliminating all injection or cross-site scripting vulnerabilities. Future modifications could introduce insecure query construction, unsafe template rendering or inappropriate exceptions to existing security policies.

Continued code review and regression testing are therefore necessary.

## 4. Evaluation of Database Architecture

The application uses three logically separated SQLite databases:

- Identity database for user accounts and authentication information.
- Case database for support requests, responses and internal notes.
- Audit database for security and operational events.

This architectural decision separates different categories of information according to their purpose and supports clearer data-management responsibilities.

SQLite was selected because of its lightweight configuration, portability and suitability for an independently demonstrable academic prototype. SQLAlchemy provides an abstraction layer that supports modular database interaction and could assist future migration to an alternative database platform.

However, separate SQLite files do not constitute complete security isolation when accessed through the same application process.

Furthermore, operations involving multiple databases are not guaranteed to be atomic. A failure during a cross-database operation could potentially result in inconsistent business records and audit information.

SQLite also introduces limitations relating to concurrent write operations, making it less suitable for a large-scale institutional deployment involving substantial simultaneous activity.

A future implementation could consider PostgreSQL, transactional audit-event mechanisms, database-level permissions and improved concurrency management.

This would increase infrastructure and maintenance complexity but could provide stronger operational reliability and scalability.

## 5. Audit Logging and Accountability

Audit logging was implemented to support accountability by recording relevant authentication and operational activities.

Recorded events include account creation, account updates, authentication attempts, case allocation, case communications and record lifecycle operations.

The audit interface is restricted to administrators, and logging deliberately excludes plaintext passwords, encryption keys and confidential case descriptions.

This supports the mitigation of repudiation threats by providing records of significant system activities.

However, the audit database is not independently tamper-proof. An individual with sufficient operating-system or database privileges could potentially modify or remove records.

The current architecture also does not guarantee complete audit consistency during cross-database transaction failures.

Future improvements should therefore consider append-only external logging, centralised security monitoring, restricted audit storage permissions and integrity verification mechanisms.

## 6. Availability and Performance

Login rate limiting and request-size restrictions were introduced to reduce the impact of excessive authentication attempts and unusually large requests.

The selected rate limit of five login submissions per minute represents a compromise between reducing automated password guessing and maintaining legitimate user access.

However, IP-based rate limiting may inconvenience users sharing a network connection. The current in-memory implementation also loses its counters when the application restarts and does not coordinate limits across multiple application instances.

A distributed rate-limiting solution using a shared storage mechanism would provide more consistent protection in a scaled deployment.

No formal load-testing results have been established within this evaluation. Consequently, the application's suitability for large-scale concurrent institutional usage remains unverified.

## 7. Usability and Accessibility

The user interface was developed using a consistent visual design, role-specific dashboards, structured forms and clear navigation.

The separation of administrative, staff and student functionality reduces unnecessary interface complexity and supports task-focused interaction.

During development, the stylesheet initially failed to apply correctly. Resolving the stylesheet configuration demonstrated the importance of verifying resource paths and browser behaviour alongside backend functionality.

Responsive styling, associated form labels and visible keyboard focus indicators were introduced to improve accessibility and usability.

Nevertheless, compliance with recognised accessibility standards cannot be claimed without a formal accessibility assessment.

Future development should include keyboard navigation testing, screen-reader evaluation, colour-contrast verification and usability testing involving representative users.

## 8. Testing and Verification

The testing strategy combines unit testing, integration testing, manual browser-based workflow verification, static security analysis and dependency vulnerability assessment.

Automated tests were designed to evaluate authentication, password hashing, encryption, role-based access control, case ownership, confidential note isolation, database integrity, audit logging, rate limiting and retention controls.

Isolated in-memory databases were selected to prevent automated tests from altering existing demonstration records.

### 8.1 Quantitative Testing Results

| Verification measure | Observed result |
|---|---|
| Automated tests collected | [25] |
| Automated tests passed | [25] |
| Automated tests failed | [0] |
| Application code coverage | [83%] |
| Bandit high-severity findings | [0%] |
| Bandit medium-severity findings | [0%] |
| Bandit low-severity findings | [0%] |
| Known dependency vulnerabilities | [0] |

Supporting evidence is maintained within the `docs/evidence` directory.

### 8.2 Critical Assessment of Testing

Automated testing improves repeatability and provides evidence that selected application behaviours can be verified consistently.

However, passing automated tests cannot establish that an application is completely secure. Code coverage indicates which code has been executed rather than whether every possible security weakness has been identified.

Similarly, static analysis and dependency vulnerability scanning are limited by their detection capabilities and available vulnerability information.

Additional testing should investigate concurrent operations, cross-database transaction failures, encryption-key recovery, session revocation, complex malicious inputs and backup restoration.

Independent penetration testing would also provide a more robust assessment before institutional deployment.

The initial automated verification achieved a 100% test pass rate, with all 17 tests completing successfully in 12.57 seconds. However, overall statement coverage was 62%, with 239 of the 635 executable statements remaining untested. Although the security service and database models achieved 100% statement coverage, administrator and staff routes achieved only 31% and 37%, respectively. These findings reveal a disparity between successful verification of individual security mechanisms and comprehensive verification of business workflows. Consequently, further testing should prioritise administrative operations, staff communications, invalid input handling and exceptional execution paths.

The automated verification process demonstrated measurable improvement through iterative development. Initially, all 17 automated tests passed, achieving 62% statement coverage. Following the identification of insufficient coverage within administrative and staff workflows, the test suite was expanded to 25 tests, increasing overall coverage to 83%, representing an improvement of 21 percentage points.

Administrator route coverage increased from 31% to 73%, while staff route coverage improved from 37% to 85%. Student route coverage similarly increased from 67% to 87%.

Database resource warnings identified during intermediate testing prompted improvements to the test fixture teardown procedure, including explicit disposal of SQLAlchemy database engines. The subsequent execution completed successfully without reported warnings.

Although the final test suite achieved a 100% pass rate, 110 executable statements remained untested. Consequently, the results provide substantial but not exhaustive evidence of application correctness and security effectiveness. Further verification should prioritise administrative exception handling, concurrent operations and database failure scenarios.

## 9. Ethical, Legal and Professional Considerations

Student support information may contain sensitive personal details, including information relating to wellbeing, disability and financial circumstances.

The application therefore incorporates confidentiality controls, restricted access, data minimisation and record lifecycle management.

Confidential staff notes are separated from student-facing communications to reduce inappropriate disclosure. Account deactivation and controlled record deletion also support responsible information management.

The prototype adopts a proposed 30-day archive retention period before records become eligible for deletion. This is a demonstration policy rather than an established institutional or statutory retention requirement.

An operational retention policy would need to reflect the university's legal obligations, business purposes and data-protection requirements.

The application should not be considered fully compliant with the UK GDPR or Data Protection Act 2018 solely because technical security controls have been implemented. Compliance would also require appropriate organisational policies, lawful processing arrangements and institutional oversight.

Assessment demonstrations should use fictional accounts and synthetic support requests, with personal information excluded from submitted evidence.

## 10. Residual Risk Assessment

| Residual risk | Indicative severity | Proposed improvement |
|---|---|---|
| Encryption-key compromise | High | Managed secret storage and key rotation |
| Privileged modification of audit records | High | Independent append-only logging |
| Cross-database transaction inconsistency | Medium–High | Transactional event delivery and reconciliation |
| SQLite concurrency limitations | Medium | Migration to PostgreSQL |
| Distributed authentication attacks | Medium | Shared rate limiting and MFA |
| Unverified backup recovery | Medium–High | Scheduled restoration testing |
| Undiscovered application vulnerabilities | Medium–High | Independent security assessment |
| Incomplete accessibility verification | Medium | Formal accessibility testing |

These ratings represent preliminary qualitative assessments and should be reconciled with the project's risk assessment methodology.

Security controls reduce identified risks but do not eliminate them. Residual risks must therefore remain subject to monitoring and periodic reassessment.

## 11. Maintenance and Future Development

A sustainable maintenance strategy should include regular dependency reviews, vulnerability scanning, automated regression testing, account permission reviews and monitoring of security events.

Future development priorities include:

1. Production HTTPS deployment and secure infrastructure configuration.
2. Multi-factor authentication for privileged accounts.
3. Managed encryption-key storage and rotation.
4. Migration to a more scalable relational database.
5. Distributed rate limiting and centralised security monitoring.
6. Improved audit-log integrity and transaction reliability.
7. Formal backup and disaster-recovery testing.
8. Independent penetration and accessibility testing.

These improvements should be prioritised according to the severity of residual risks rather than introduced solely to increase system complexity.

## 12. Reflection on the Secure Software Development Lifecycle

The development process demonstrated that security is most effective when incorporated throughout the software lifecycle rather than introduced after functional implementation.

Requirements analysis and threat modelling informed the selection of authentication, encryption, authorisation and audit controls.

Incremental development and GitHub version control supported the separation of development activities into identifiable stages.

Technical challenges encountered during development included virtual environment activation, Python module imports, database model registration, CSRF session handling, duplicate authentication endpoints and stylesheet configuration.

These challenges highlighted the importance of systematic debugging, incremental verification and testing each component before introducing additional functionality.

The experience also reinforced the distinction between implementing a security mechanism and demonstrating its effectiveness through reproducible evidence.

## 13. Conclusion

The Student Support Case Management System provides a structured and security-focused approach to managing student support activities.

The application incorporates modular development, logically separated databases, established authentication and encryption libraries, role-based permissions, object-level authorisation and security audit logging.

Its principal strength is the integration of security considerations with the identified business requirements rather than treating security as an isolated technical feature.

Nevertheless, limitations relating to database concurrency, cross-database consistency, audit integrity, encryption-key management and production infrastructure remain significant.

The implemented solution is therefore best characterised as a functional academic prototype that demonstrates secure software development principles, rather than a fully accredited production-ready institutional system.

Further independent assessment, operational testing and infrastructure improvements would be necessary before processing real student support information.


## 14. References

Biryukov, A., Dinu, D., Khovratovich, D., & Josefsson, S.
(2021). *Argon2 memory-hard function for password hashing
and proof-of-work applications* (RFC 9106).
https://doi.org/10.17487/RFC9106

Cryptography Developers. (n.d.). *Fernet (symmetric
encryption)*. https://cryptography.io/en/stable/fernet/

Information Commissioner's Office. (n.d.).
*Principle (e): Storage limitation*.
https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/data-protection-principles/a-guide-to-the-data-protection-principles/storage-limitation/

OWASP Foundation. (n.d.-a). *Authentication cheat sheet*.
https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html

OWASP Foundation. (n.d.-b). *Authorization cheat sheet*.
https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html

OWASP Foundation. (n.d.-c). *Logging cheat sheet*.
https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html

Souppaya, M., Scarfone, K., & Dodson, D. (2022).
*Secure Software Development Framework (SSDF) version 1.1:
Recommendations for mitigating the risk of software
vulnerabilities* (NIST SP 800-218).
National Institute of Standards and Technology.
https://doi.org/10.6028/NIST.SP.800-218

SQLAlchemy. (n.d.). *Session basics*.
https://docs.sqlalchemy.org/en/20/orm/session_basics.html
