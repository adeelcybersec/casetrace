# Package diagram

Which service files call which. No path makes a circle.

```mermaid
flowchart TD
    es["export.services"] --> rs["reports.services"]
    es --> cs["cases.services"]
    es --> ck["export.checkpoints"]
    es --> cu["custody.services"]
    rs --> cs
    rs --> ck
    rs --> cu
    rs --> ev["evidence.services"]
    rs --> st["evidence.storage"]
    es --> ev
    ck --> cu
    ck --> cp["export.comparison"]
    cp --> cu
    cp --> ev
    ck --> sg["export.signing"]
    es --> cp
    es --> sg
    ch["custody.handovers"] --> ev
    ch --> cu
    ev --> cu
    ev --> st
    cs --> cu
```

The name before the dot is the package, which is a Django app. `accounts.services` calls no other app, and `verifier` is fully separate, so they are not drawn.
