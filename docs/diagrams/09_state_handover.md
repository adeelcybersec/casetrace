# State diagram: handover

The states of one handover. The holder changes only on the way to Accepted.

```mermaid
stateDiagram-v2
    [*] --> Pending : holder sends
    Pending --> Accepted : receiver accepts / change holder, add entry
    Pending --> Rejected : receiver rejects with a reason
    Pending --> Cancelled : sender cancels
    Accepted --> [*]
    Rejected --> [*]
    Cancelled --> [*]
```
