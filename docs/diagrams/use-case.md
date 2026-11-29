
# Use Case Diagram

```mermaid
flowchart LR
    S[Student]
    T[Support Staff]
    A[Administrator]

    subgraph System["Student Support Case Management System"]
        U1([Log in and log out])
        U2([Submit support request])
        U3([View own cases])
        U4([Respond to case queries])
        U5([View assigned cases])
        U6([Update case status])
        U7([Manage confidential notes])
        U8([Manage user accounts])
        U9([Assign support cases])
        U10([Archive and delete eligible cases])
        U11([Review audit logs])
        U12([View dashboard])
        U13([Restore archived cases])
        U14([Send case query])
    end

    S --- U1
    S --- U2
    S --- U3
    S --- U4
    S --- U12

    T --- U1
    T --- U5
    T --- U6
    T --- U7
    T --- U12
    T --- U14

    A --- U1
    A --- U6
    A --- U8
    A --- U9
    A --- U10
    A --- U11
    A --- U12
    A --- U13
```

Use cases represent authorised business interactions.

Access remains subject to account status, role permissions,
case ownership, staff assignment and lifecycle restrictions.

This is a Mermaid representation of UML-style use cases.
