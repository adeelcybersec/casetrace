# Deployment diagram

Where each part runs in production. The demonstration copy runs on Railway, with files on its disk (D-94). It uses no outside service (CR-10).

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
    subgraph outside["Outsider's computer"]
        verify["Python and verify.py"]
    end
    browser -->|"HTTPS"| django
    key --> django
    django --> pg
    browser -.->|"ZIP file, sent by the case manager"| verify
```

**Parts, for redrawing in StarUML**

- **Nodes:** User's computer or phone, Server, Database server, Outsider's computer
- **Execution environments:** Browser, Docker container, Python
- **Artifacts:** Docker image (Django and the built React files), signing key, `verify.py`, exported ZIP
- **Connections:** HTTPS from the browser to the server; PostgreSQL protocol from the server to the database
