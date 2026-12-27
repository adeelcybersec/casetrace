# State diagram: case

The states of a case and the events that change them.

```mermaid
stateDiagram-v2
    [*] --> Draft : case created
    Draft --> Open : first investigator added
    Open --> InReview : report sent
    InReview --> Open : report returned
    InReview --> Approved : report approved
    Approved --> Closed : lead closes
    Approved --> Open : lead reopens with a reason
    Closed --> Open : lead reopens with a reason
    Closed --> [*]
    state "In review" as InReview
```
