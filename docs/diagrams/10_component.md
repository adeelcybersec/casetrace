# Component diagram

The parts of the software and what each one uses.

```mermaid
flowchart TB
    react["React screens"] -->|"JSON over HTTPS"| api["Django views<br/>and permissions"]
    react -->|"login"| allauth["django-allauth"]
    api --> services["Services<br/>cases, evidence, custody, reports, export,<br/>tasks, organizations, notifications, audit"]
    services --> storage["Storage<br/>R2 or local folder"]
    services --> signing["Signing<br/>Ed25519"]
    services --> pdf["PDF<br/>ReportLab"]
    services --> email["Email<br/>SMTP"]
    services --> db[("PostgreSQL")]
    allauth --> db
    signing -.->|"signed ZIP file"| verifier["Checker<br/>verify.py"]
```

**Parts, for redrawing in StarUML**

- **Components:** React screens, Django views and permissions, django-allauth, Services, Storage, Signing, PDF, Email, PostgreSQL, Checker
- **Provided interfaces:** `/api` by the views; `/_allauth` by django-allauth; `save`, `open_file`, `make_link` and `remove` by Storage
- **Dependencies:** as the arrows show. The Checker shares only the file format with the rest. It imports no CaseTrace code.
