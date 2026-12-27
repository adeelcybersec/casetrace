# Sequence diagram: export

How a case is closed, signed and then checked by an outsider.

```mermaid
sequenceDiagram
    actor Sana
    actor Lawyer
    participant X as export.services
    participant C as custody.services
    participant K as export.checkpoints
    participant S as export.signing
    participant F as verify.py
    Sana->>X: close the case
    X->>X: check report, handovers and outcomes
    X->>K: check_record
    K->>C: verify_chain
    K->>K: compare checkpoints and tables
    X->>C: append_entry CASE_CLOSED
    X->>K: make_checkpoint
    K->>S: sign entry count and last hash
    X-->>Sana: case is Closed
    Sana->>X: download the export
    X->>K: check_record
    X->>X: build the files and package.json
    X->>S: sign the bytes of package.json
    X-->>Sana: ZIP file
    Sana->>Lawyer: ZIP file
    Sana->>Lawyer: key fingerprint, by phone
    Lawyer->>F: verify case.zip with the fingerprint
    F-->>Lawyer: unchanged, or the wrong entry
```
