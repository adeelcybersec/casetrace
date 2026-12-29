# Package diagram

Which service files call which. No path makes a circle. The apps as a whole do depend on each other, for example `custody` and `evidence`.

```mermaid
flowchart TD
    es["export.services"] --> cs["cases.services"]
    es --> ck["export.checkpoints"]
    es --> cp["export.comparison"]
    es --> sg["export.signing"]
    es --> st["evidence.storage"]
    es --> cu["custody.services"]
    rs["reports.services"] --> cs
    rs --> ck
    rs --> cu
    rs --> ev["evidence.services"]
    rs --> au["audit.services"]
    rs --> no["notifications.services"]
    ck --> cu
    ck --> cp
    ck --> sg
    cp --> cu
    cp --> ev
    ch["custody.handovers"] --> ev
    ch --> cu
    ch --> no
    ev --> cu
    ev --> st
    cs --> cu
    cs --> no
    cs --> og["organizations.services"]
    og --> au
    og --> no
    ts["tasks.services"] --> au
    ts --> no
    as["accounts.services"] --> au
    cu --> au
```

The name before the dot is the package, which is a Django app. `verifier` is fully separate, so it is not drawn. Views, models, serializers and `cases/dashboard.py` are not service files.
