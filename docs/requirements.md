## 1. Introduction and Business Context

The Student Support Service relies on email and spreadsheet based processes to manage student support requests.
This creates challenges relating to confidentiality, inconsistent case management and limited accountability.

The proposed Student Support Case Management System aims to centralise these processes through a secure, role based web application. The system will enable students to submit and monitor support requests while allowing authorised staff to manage cases and administrators to oversee service operations.

Given the sensitive nature of wellbeing, disability and financial information, security and privacy must be integrated throughout the Secure Software Development Lifecycle (SSDLC).

## 2. Business Objectives

| ID | Business objective |
|---|---|
| BO-01 | Centralise student support requests within a secure system. |
| BO-02 | Improve the efficiency and consistency of case management. |
| BO-03 | Protect sensitive student information from unauthorised access. |
| BO-04 | Improve accountability through auditable system activities. |
| BO-05 | Enable students to monitor the progress of their requests. |
| BO-06 | Support responsible, privacy-conscious data management. |
| BO-07 | Enable administrators to manage users, case allocation and service oversight. |

## 3. Stakeholder Analysis

| Stakeholder | Primary needs | Security concerns |
|---|---|---|
| Students | Submit requests, monitor progress and respond to staff. | Confidentiality, privacy and account protection. |
| Support staff | Manage assigned cases, update statuses and record internal notes. | Unauthorised access, inaccurate records and information disclosure. |
| Administrators | Manage accounts, allocate cases and monitor system activity. | Privilege misuse, accountability and system integrity. |
| University management | Reliable, efficient and responsible support services. | Regulatory compliance, reputational damage and service continuity. |
| System maintainers | Maintain, troubleshoot and securely update the application. | Vulnerable dependencies, secret exposure and configuration errors. |

## 4. Functional Requirements

| ID | Requirement | Priority | Business objective |
|---|---|---|---|
| FR-01 | Users shall authenticate before accessing protected resources. | Must | BO-03 |
| FR-02 | Students shall create support requests using an approved category and description. | Must | BO-01 |
| FR-03 | Students shall view only their own support cases. | Must | BO-03, BO-05 |
| FR-04 | Students shall monitor the current status of their cases. | Must | BO-05 |
| FR-05 | Students shall respond to requests for additional information on their own cases. | Must | BO-02, BO-05 |
| FR-06 | Staff shall view cases assigned to them. | Must | BO-02, BO-03 |
| FR-07 | Authorised staff shall update case statuses. | Must | BO-02 |
| FR-08 | Staff shall create confidential internal case notes. | Must | BO-02, BO-03 |
| FR-09 | Administrators shall create, update and deactivate user accounts. | Must | BO-07 |
| FR-10 | Administrators shall assign and reassign support cases. | Must | BO-02, BO-07 |
| FR-11 | Administrators shall archive eligible closed cases. | Must | BO-06, BO-07 |
| FR-12 | The system shall record security-relevant and case-management activities. | Must | BO-04 |
| FR-13 | Administrators shall review audit records. | Must | BO-04, BO-07 |
| FR-14 | Authorised users shall search and filter accessible cases. | Should | BO-02 |
| FR-15 | The system shall display role-specific dashboard summaries. | Should | BO-02, BO-05 |
| FR-16 | Users shall securely terminate their authenticated sessions. | Must | BO-03 |
| FR-17 | Administrators shall securely delete eligible records according to retention rules. | Must | BO-06 |
| FR-18 | The system shall automatically generate unique case identifiers and maintain submission and update timestamps. | Must | BO-01, BO-04 |

## 5. Role Based Access Control Matrix

The system will implement RoleBased Access Control (RBAC) to restrict access according to users' responsibilities.
The principle of least privilege will be applied to minimise unnecessary access to sensitive information.

| Operation | Student | Staff | Administrator |
|---|---|---|---|
| Submit support requests | Own | No | No |
| View support cases | Own | Assigned | All |
| Respond to case queries | Own | Assigned | No |
| Update case status | No | Assigned | All |
| Create internal notes | No | Assigned | No |
| Read internal notes | No | Assigned | No |
| Assign and reassign cases | No | No | Yes |
| Create user accounts | No | No | Yes |
| Update user accounts | No | No | Yes |
| Deactivate accounts | No | No | Yes |
| Archive closed cases | No | No | Yes |
| Delete eligible records | No | No | Yes |
| Review audit logs | No | No | Yes |
| Access own dashboard | Yes | Yes | Yes |
| Log out | Yes | Yes | Yes |

Access restrictions shall be enforced on the server rather
than relying solely on the visibility of interface elements.
Every protected request shall be checked against the user's
role, account status and relevant record ownership.

Administrative privileges shall not automatically grant
access to confidential staff notes. This separation of
responsibilities reduces the risk of unnecessary disclosure.

## 6. Data Classification and Sensitivity

Data shall be classified according to its sensitivity, business value and the potential impact of unauthorised access, modification or disclosure.

| Data asset | Classification | Required protection |
|---|---|---|
| Public support information | Public | Integrity protection |
| Support categories | Public | Input validation |
| Student ID | Confidential | Restricted access |
| Student name | Confidential | Restricted access |
| Course information | Confidential | Restricted access |
| Email address | Confidential | Access control |
| Support request ID | Internal | Object-level authorisation |
| Support description | Restricted | Encryption and access control |
| Wellbeing and disability information | Restricted | Encryption and strict access control |
| Financial concerns | Restricted | Encryption and access control |
| Internal staff notes | Restricted | Encryption and staff-only access |
| Case status and timestamps | Confidential | Access and integrity controls |
| Staff assignment | Confidential | Role-based access control |
| Password credentials | Restricted | Salted password hashing |
| Encryption keys | Restricted | External secret management |
| Audit records | Restricted | Access and integrity controls |

Support descriptions and internal notes may contain
health-related information that constitutes special
category personal data. Financial information is also sensitive, although it is not automatically classified as special category data.

Only synthetic student records shall be used during
development, testing and demonstration.

Authentication data, case records and audit information shall be logically separated using dedicated databases.
This supports separation of responsibilities and reduces unnecessary coupling between application components.

Database separation alone does not guarantee isolation.
Access restrictions, encryption and secure configuration shall provide additional protection.

## 7. Security Requirements

Security requirements are derived from the business
objectives, functional requirements and sensitivity of the information processed by the system.

| ID | Security requirement | Related functional requirements |
|---|---|---|
| SR-01 | All protected resources shall require authentication. | FR-01 |
| SR-02 | Passwords shall be protected using salted Argon2id hashing. | FR-01, FR-09 |
| SR-03 | Server-side role-based authorisation shall restrict protected operations. | FR-03, FR-06, FR-09, FR-10 |
| SR-04 | Object-level access checks shall prevent unauthorised access to individual cases. | FR-03, FR-05, FR-06 |
| SR-05 | Sensitive case descriptions, responses and internal notes shall be encrypted at rest. | FR-02, FR-05, FR-08 |
| SR-06 | All user input shall undergo server-side validation. | FR-02, FR-05, FR-07, FR-09 |
| SR-07 | Parameterised database operations shall prevent SQL injection. | FR-02, FR-09, FR-14 |
| SR-08 | Context-appropriate output escaping shall prevent cross-site scripting. | FR-02, FR-05, FR-08 |
| SR-09 | State-changing browser requests shall require valid CSRF tokens. | FR-02, FR-07, FR-09, FR-10, FR-11, FR-17 |
| SR-10 | Sessions shall use secure cookie settings and defined expiration rules. | FR-01, FR-16 |
| SR-11 | Authentication attempts shall be rate limited. | FR-01 |
| SR-12 | Security-relevant activities shall be recorded in audit logs without exposing sensitive content. | FR-12, FR-13 |
| SR-13 | Application secrets and encryption keys shall not be committed to version control. | FR-01, FR-02, FR-08 |
| SR-14 | Security headers shall reduce common browser-based threats. | All browser-facing requirements |
| SR-15 | Error responses shall not disclose stack traces, credentials or internal configuration. | All functional requirements |
| SR-16 | Deactivated accounts shall be denied access, including previously authenticated sessions. | FR-01, FR-09 |
| SR-17 | Archiving and deletion shall require authorisation, validation and audit recording. | FR-11, FR-17 |
| SR-18 | Production deployments shall use encrypted HTTPS communication. | All browser-facing requirements |
| SR-19 | Internal staff notes shall never be returned through student-facing responses. | FR-03, FR-08 |
| SR-20 | Dependencies shall be reviewed for known vulnerabilities. | All functional requirements |
| SR-21 | Backup and recovery procedures shall protect data availability. | FR-02, FR-12, FR-18 |
| SR-22 | Case status changes shall follow validated business rules. | FR-07 |
| SR-23 | Audit records shall be protected against unauthorised modification and deletion. | FR-12, FR-13 |
| SR-24 | Requests shall have defined input-size limits to reduce resource-exhaustion risks. | FR-01, FR-02, FR-05, FR-08 |

These requirements support the three fundamental
information security objectives:

- Confidentiality: preventing unauthorised disclosure.
- Integrity: preventing unauthorised or invalid modification.
- Availability: maintaining reliable access for authorised users.

Each security requirement shall be linked to identified threats, implemented controls and corresponding verification tests within the requirements traceability matrix.


## 8. Non-Functional Requirements

| ID | Requirement | Acceptance measure |
|---|---|---|
| NFR-01 | Usability | Users can complete their principal tasks through clear navigation and role-specific dashboards. |
| NFR-02 | Performance | Typical dashboard requests should complete within two seconds under a defined local test workload. |
| NFR-03 | Maintainability | Code shall be organised into modular components with clear responsibilities. |
| NFR-04 | Reliability | Invalid operations shall not corrupt existing records. |
| NFR-05 | Accessibility | Forms shall include descriptive labels, keyboard navigation and readable colour contrast. |
| NFR-06 | Portability | The application shall support reproducible installation using documented dependencies. |
| NFR-07 | Scalability | The architecture shall permit future migration to a more scalable database platform. |
| NFR-08 | Testability | Core functionality and security controls shall support automated verification. |
| NFR-09 | Compatibility | The interface shall support modern desktop and mobile browsers. |
| NFR-10 | Recoverability | A documented backup and restoration procedure shall be provided and tested. |

## 9. Ethical and Regulatory Requirements

The system processes potentially sensitive personal information. Its design must therefore consider confidentiality, transparency, accountability and responsible data management.

The following requirements are informed by UK GDPR and the Data Protection Act 2018, as amended.

| ID | Ethical requirement | Proposed implementation |
|---|---|---|
| ER-01 | Data minimisation | Collect only information necessary for providing student support. |
| ER-02 | Purpose limitation | Restrict information use to legitimate support activities. |
| ER-03 | Confidentiality | Apply encryption and least-privilege access controls. |
| ER-04 | Accuracy | Validate information and maintain appropriate update mechanisms. |
| ER-05 | Storage limitation | Provide controlled archiving and deletion mechanisms. |
| ER-06 | Accountability | Maintain security-relevant audit records. |
| ER-07 | Transparency | Explain the purpose and handling of personal information through a privacy notice. |
| ER-08 | Responsible testing | Use exclusively synthetic demonstration and testing data. |
| ER-09 | Accessibility | Avoid unnecessary barriers to accessing support services. |

Wellbeing and disability records may contain special category personal data. A real deployment would require the university to establish an appropriate lawful basis, relevant special category processing conditions, retention policies and data protection responsibilities.

This academic prototype does not constitute certification of legal or regulatory compliance.

## 10. Business Rules and Constraints

| ID | Business rule |
|---|---|
| BR-01 | Every support request shall belong to an identifiable student account. |
| BR-02 | Newly submitted cases shall receive the status New. |
| BR-03 | Valid categories are Academic, Financial, Wellbeing, Disability, Accommodation and Other. |
| BR-04 | Valid statuses are New, In Progress, Awaiting Student and Closed. |
| BR-05 | Students shall access only their own cases. |
| BR-06 | Staff shall access only cases assigned to them. |
| BR-07 | Internal notes shall remain accessible only to authorised assigned staff. |
| BR-08 | Administrators shall manage users, case assignments and system oversight. |
| BR-09 | Closed cases may be archived by authorised administrators. |
| BR-10 | Deletion shall require eligibility checks, explicit confirmation and audit recording. |
| BR-11 | Deactivated accounts shall not access protected resources. |
| BR-12 | Submission and update timestamps shall be generated by the system. |
| BR-13 | Roles shall not be selectable by unauthorised users. |
| BR-14 | Archived cases shall be read-only until restored by an authorised administrator. |

### 10.1 Case Status Transitions

| Current status | Permitted next status |
|---|---|
| New | In Progress |
| In Progress | Awaiting Student, Closed |
| Awaiting Student | In Progress |
| Closed | None |

Archiving is a separate record-management operation and is not an additional case status.

## 11. Requirements Traceability Matrix

The following preliminary matrix links business objectives to functional requirements, security requirements, anticipated threats and proposed verification activities.

Threat identifiers will be expanded in the STRIDE threat model. Verification identifiers will be expanded in the test plan.

| Business objective | Functional requirement | Security requirement | Threat category | Proposed verification |
|---|---|---|---|---|
| BO-03 | FR-01 | SR-01, SR-02, SR-11 | Spoofing | T-01: Authentication and rate limiting |
| BO-03 | FR-03 | SR-03, SR-04 | Information Disclosure, Elevation of Privilege | T-02: Cross-account access |
| BO-01 | FR-02 | SR-05, SR-06, SR-07, SR-08, SR-09 | Tampering, Information Disclosure | T-03: Secure case creation |
| BO-05 | FR-04, FR-05 | SR-04, SR-05, SR-06 | Information Disclosure, Tampering | T-04: Student case tracking and responses |
| BO-02 | FR-06, FR-07 | SR-03, SR-04, SR-22 | Elevation of Privilege, Tampering | T-05: Staff authorisation and status transitions |
| BO-03 | FR-08 | SR-05, SR-08, SR-19 | Information Disclosure | T-06: Confidential note isolation |
| BO-07 | FR-09 | SR-02, SR-03, SR-09, SR-16 | Spoofing, Elevation of Privilege | T-07: Account management |
| BO-07 | FR-10 | SR-03, SR-09, SR-12 | Tampering, Repudiation | T-08: Case assignment |
| BO-06 | FR-11, FR-17 | SR-17, SR-12 | Tampering, Repudiation | T-09: Archive and deletion controls |
| BO-04 | FR-12, FR-13 | SR-12, SR-23 | Repudiation, Tampering | T-10: Audit logging |
| BO-02 | FR-14, FR-15 | SR-04, SR-07 | Information Disclosure, Tampering | T-11: Search and dashboard isolation |
| BO-03 | FR-16 | SR-10 | Spoofing | T-12: Session termination |
| BO-04 | FR-18 | SR-06, SR-12 | Tampering, Repudiation | T-13: Identifier and timestamp integrity |
| BO-03 | Cross-cutting | SR-13, SR-14, SR-15, SR-18 | Information Disclosure | T-14: Secure configuration |
| BO-06 | Cross-cutting | SR-20, SR-21, SR-24 | Denial of Service, Tampering | T-15: Dependencies, recovery and request limits |

This matrix represents planned verification rather than completed testing. It shall be updated throughout development to reflect actual implementation and test evidence.

## 12. Acceptance Criteria

The application will be considered ready for assessment when:

- Students can submit, view and monitor their own support requests.
- Staff can manage assigned cases and create confidential notes.
- Administrators can manage accounts, allocate cases and oversee audit records.
- Unauthorised requests are rejected by server-side controls.
- Passwords are securely hashed.
- Sensitive case content is encrypted at rest.
- Invalid inputs and unauthorised status transitions are rejected.
- Cross-site request forgery protections are verified.
- Account deactivation prevents continued protected access.
- Archiving and eligible deletion operations function securely.
- Unit, integration and end-to-end tests have been executed.
- Test outcomes and outstanding defects are documented accurately.
- Installation and deployment instructions are reproducible.
- Requirements, threats, controls and tests are traceable.
- GitHub history demonstrates genuine iterative development.
- Generative AI assistance is accurately disclosed.

## 13. Assumptions and Scope Limitations

### Assumptions

- The application represents a single university support service.
- User accounts are provisioned by authorised administrators.
- Students, staff and administrators have distinct responsibilities.
- All demonstration records are synthetic.
- Retention and deletion rules are configurable prototype decisions rather than approved university policies.

### Scope limitations

- Integration with university single sign-on is outside the initial scope.
- Live university information systems are not connected.
- The prototype does not process actual student records.
- External email and SMS notifications are outside the initial scope.
- File attachments are excluded to reduce unnecessary security complexity.
- Production readiness would require additional institutional security, privacy and operational reviews.

These limitations prioritise the secure implementation of essential business workflows while controlling project complexity.

## 14. References

Leeds Trinity University. (2026). COM7033 Assessment 1 brief 2026-27: Secure software development.

Leeds Trinity University. (2026). COM7033 assessment scenario: Student support case management system.

Additional security, technical and regulatory references will be verified and added throughout development.
