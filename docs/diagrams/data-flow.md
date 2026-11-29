
# Level 1 Data Flow Diagram

```mermaid
flowchart TD
    S[Student]
    T[Support Staff]
    A[Administrator]

    P1((1.0 Authentication))
    P2((2.0 Student Support))
    P3((3.0 Case Management))
    P4((4.0 Administration))
    P5((5.0 Audit Service))

    D1[(D1 Identity Database)]
    D2[(D2 Case Database)]
    D3[(D3 Audit Database)]

    S -->|Credentials| P1
    T -->|Credentials| P1
    A -->|Credentials| P1
    P1 -->|Authentication result| S
    P1 -->|Authentication result| T
    P1 -->|Authentication result| A

    P1 -->|Account lookup| D1
    D1 -->|Account and password hash| P1

    S -->|Support request and response| P2
    P2 -->|Authorised case information| S
    P2 -->|Encrypted case content| D2
    D2 -->|Own case records| P2

    T -->|Status changes and notes| P3
    P3 -->|Assigned case information| T
    P3 -->|Case updates| D2
    D2 -->|Assigned case records| P3

    A -->|Account management| P4
    A -->|Assignment and archive requests| P4
    P4 -->|Administrative results| A
    P4 -->|Account updates| D1
    P4 -->|Case allocation and lifecycle updates| D2

    P1 -->|Authentication events| P5
    P2 -->|Case creation events| P5
    P3 -->|Case modification events| P5
    P4 -->|Administrative events| P5
    P5 -->|Audit metadata| D3
    D3 -->|Audit records| P5
    P5 -->|Authorised audit results| P4
```

All external interactions cross TB-01.

Application processes enforce role and record-level
authorisation at TB-02.

Database interactions cross TB-03 and audit operations
cross TB-04.

Sensitive case content must be encrypted before storage.
Audit events must exclude confidential case content.
