# Package diagram

Which service files call which. No path makes a circle. The apps as a whole do depend on each other, for example `custody` and `evidence`.

```mermaid
flowchart TD
    es["export.services"] --> cs["cases.services"]
    es --> ck["export.checkpoints"]
    es --> st["evidence.storage"]
    es --> cu["custody.services"]
    rs["reports.services"] --> cs
    rs --> ck
    rs --> cu
    rs --> ev["evidence.services"]
    ck --> cu
    ck --> cp["export.comparison"]
    cp --> cu
    cp --> ev
    cp --> ex["evidence.examination"]
    in["evidence.indicators"] --> ti["evidence.timeline"]
    de["evidence.demo"] --> cs
    de --> ev
    de --> ex
    qc["evidence.quick_check"] --> ex
    qc --> ev
    de --> qc
    ex --> ev
    ex --> cu
    ex --> st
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
