# Class diagram

The main classes, with generalization and aggregation.

```mermaid
classDiagram
    class User {
        email
        is_active
        can_create_cases
    }
    class Case {
        number
        title
        state
    }
    class CaseMember {
        role
    }
    class EvidenceItem {
        <<abstract>>
        number
        created_at
    }
    class Exhibit {
        seal_number
        holder
        outcome
    }
    class DigitalFile {
        kind
        size
        sha256
    }
    class Handover {
        purpose
        state
    }
    class CustodyEntry {
        sequence
        action
        prev_hash
        entry_hash
    }
    class Report {
        version
        state
    }
    class Review {
        decision
        comment
    }
    class Checkpoint {
        entry_count
        last_hash
        signature
    }
    EvidenceItem <|-- Exhibit
    EvidenceItem <|-- DigitalFile
    Case "1" o-- "0..*" EvidenceItem
    Case "1" -- "1..*" CaseMember
    User "1" -- "0..*" CaseMember
    Exhibit "1" -- "1..*" DigitalFile
    Exhibit "0..*" --> "1" User : held by
    Exhibit "1" -- "0..*" Handover
    Case "1" -- "1..*" CustodyEntry
    Case "1" -- "0..*" Report
    Report "1" -- "0..1" Review
    Case "1" -- "0..*" Checkpoint
```

- **Generalization** (hollow triangle): an `Exhibit` *is a* kind of `EvidenceItem`, and so is a `DigitalFile`.
- **Aggregation** (hollow diamond): a `Case` *has* evidence items.
- `Note`, `HashCheck`, `Examination` and `Finding` are left out to keep the diagram small. They are in the database diagram.
