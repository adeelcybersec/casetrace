# Context model

CaseTrace and the people and outside systems around it.

```mermaid
flowchart LR
    team["Team members of each<br/>organization, and administrator"] --> ct["CaseTrace"]
    ct -->|"signed ZIP file, given by the case manager"| outsider["Outsider<br/>lawyer or examiner"]
    ct <-->|"confirms an email"| google["Google login"]
    ct -->|"links and notices by email"| mail["Email service"]
    ct <-->|"private files"| r2["Cloudflare R2<br/>or local folder"]
    tool["Forensic tool<br/>such as FTK Imager"] -.->|"a person types the hash"| team
```
