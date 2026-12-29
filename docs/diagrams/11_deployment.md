# Deployment diagram

Where each part runs in production. The demonstration copy runs on Railway, with files on its disk (D-94). R2, Google login and email are optional there.

```mermaid
flowchart LR
    subgraph user["User's computer or phone"]
        browser["Browser<br/>React screens"]
    end
    subgraph host["Server"]
        subgraph container["Docker container"]
            django["Django<br/>and built React files"]
        end
        key["Signing key<br/>file on the data volume"]
    end
    subgraph data["Database server"]
        pg[("PostgreSQL 16")]
    end
    subgraph cloud["Outside services"]
        r2["Cloudflare R2"]
        google["Google login"]
        mail["Email service"]
    end
    subgraph outside["Outsider's computer"]
        verify["Python and verify.py"]
    end
    browser -->|"HTTPS"| django
    browser -->|"60-second link"| r2
    key --> django
    django --> pg
    django --> r2
    django --> google
    django --> mail
    browser -.->|"ZIP file, sent by the case manager"| verify
```

**Parts, for redrawing in StarUML**

- **Nodes:** User's computer or phone, Server, Database server, Cloudflare R2, Google, Email service, Outsider's computer
- **Execution environments:** Browser, Docker container, Python
- **Artifacts:** Docker image (Django and the built React files), signing key, `verify.py`, exported ZIP
- **Connections:** HTTPS from the browser to the server and to R2; PostgreSQL protocol from the server to the database; HTTPS from the server to R2 and Google; SMTP to the email service
