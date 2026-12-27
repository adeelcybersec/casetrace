# Sequence diagram: handover

How the holder changes only after the receiver accepts.

```mermaid
sequenceDiagram
    actor Ali
    actor Bilal
    participant V as Handover view
    participant H as custody.handovers
    participant E as evidence.services
    participant C as custody.services
    participant DB as PostgreSQL
    Ali->>V: send E01 to Bilal, with a purpose
    V->>H: send_handover
    H->>DB: lock case, save handover as Pending
    V-->>Ali: waiting for Bilal, you still hold it
    Bilal->>V: accept
    V->>H: accept_handover
    H->>DB: begin transaction, lock case
    alt still Pending and Bilal is the receiver
        H->>DB: set handover to Accepted
        H->>E: set_holder to Bilal
        E->>DB: save holder
        H->>C: append_entry HANDOVER_ACCEPTED
        C->>DB: save entry
        H->>DB: commit
        V-->>Bilal: you now hold this item, entry 4
    else already answered
        H->>DB: roll back
        V-->>Bilal: 409 already answered
    end
```
