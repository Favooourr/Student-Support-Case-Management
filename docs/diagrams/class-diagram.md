
# UML Class Diagram

```mermaid
classDiagram
    class User {
        +Integer id
        +String student_id
        +String full_name
        +String email
        +String course
        +String password_hash
        +String role
        +Boolean is_active
        +Integer session_version
        +DateTime created_at
        +DateTime updated_at
    }

    class SupportCase {
        +Integer id
        +String reference
        +Integer student_id
        +String category
        +Text description_encrypted
        +String status
        +Integer assigned_staff_id
        +Boolean is_archived
        +DateTime created_at
        +DateTime updated_at
        +DateTime closed_at
        +DateTime archived_at
    }

    class CaseResponse {
        +Integer id
        +Integer case_id
        +Integer author_id
        +Text content_encrypted
        +DateTime created_at
    }

    class InternalNote {
        +Integer id
        +Integer case_id
        +Integer staff_id
        +Text content_encrypted
        +DateTime created_at
    }

    class AuditEvent {
        +Integer id
        +Integer actor_id
        +String action
        +String resource_type
        +String resource_id
        +String outcome
        +DateTime created_at
    }

    User "1" --> "0..*" SupportCase : submits
    User "0..1" --> "0..*" SupportCase : assigned
    SupportCase "1" --> "0..*" CaseResponse : contains
    SupportCase "1" --> "0..*" InternalNote : contains
    User "1" --> "0..*" CaseResponse : authors
    User "1" --> "0..*" InternalNote : authors
    User "0..1" --> "0..*" AuditEvent : performs
```

Associations between different databases represent logical
application-level relationships rather than enforced
cross-database foreign keys.

The model will be updated to reflect the implemented
database schema.
