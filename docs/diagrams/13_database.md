# Database diagram

The tables and how they are linked. All columns are in `02_DESIGN.md` section 9.

```mermaid
erDiagram
    USER ||--o{ CASEMEMBER : "is"
    CASE ||--|{ CASEMEMBER : "has"
    CASE ||--o{ NOTE : "has"
    EXHIBIT |o--o{ NOTE : "about"
    CASE ||--o{ EXHIBIT : "has"
    CASE ||--o{ DIGITALFILE : "has"
    EXHIBIT ||--|{ DIGITALFILE : "has"
    USER ||--o{ EXHIBIT : "holds"
    DIGITALFILE ||--o{ HASHCHECK : "checked by"
    DIGITALFILE ||--o{ EXAMINATION : "examined by"
    EXHIBIT ||--o{ HANDOVER : "moved by"
    USER ||--o{ HANDOVER : "sends or receives"
    CASE ||--|{ CUSTODYENTRY : "recorded in"
    USER ||--o{ CUSTODYENTRY : "writes"
    CASE ||--o{ REPORT : "has"
    REPORT ||--o{ FINDING : "has"
    EXHIBIT |o--o{ FINDING : "used by"
    REPORT ||--o| REVIEW : "decided by"
    CASE ||--o{ CHECKPOINT : "signed at"
```
