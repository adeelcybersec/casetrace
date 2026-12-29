# Use case diagram

What each actor can do, with one include and one extend.

```mermaid
flowchart LR
    member(["Team member"])
    admin(["Administrator"])
    manager(["Case manager"])
    owner(["Organization owner"])
    inv(["Investigator"])
    analyst(["Forensic analyst"])
    out(["Outsider"])
    google(["Google"])
    subgraph boundary["CaseTrace and its checker"]
        uc1(("UC-01 Log in"))
        uc2(("UC-02 Manage accounts"))
        uc3(("UC-03 Open a case"))
        uc4(("UC-04 Register evidence"))
        uc5(("UC-05 Hand over an exhibit"))
        uc6(("UC-06 Write a report"))
        uc7(("UC-07 Review a report"))
        uc8(("UC-08 Close and export a case"))
        uc9(("UC-09 Check an exported file"))
        uc10(("UC-10 Check the custody chain"))
        uc11(("UC-11 Lock password login"))
        uc12(("UC-12 Manage an organization"))
        uc13(("UC-13 Plan and do tasks"))
        uc14(("UC-14 Read the audit log"))
    end
    member --- uc1
    member --- uc5
    google --- uc1
    member --- uc12
    admin --- uc2
    admin --- uc14
    owner --- uc3
    owner --- uc12
    manager --- uc3
    manager --- uc4
    manager --- uc7
    manager --- uc8
    manager --- uc13
    inv --- uc4
    inv --- uc6
    inv --- uc13
    analyst --- uc6
    analyst --- uc13
    out --- uc9
    uc7 -.->|"include"| uc10
    uc8 -.->|"include"| uc10
    uc11 -.->|"extend"| uc1
```

**Parts, for redrawing in StarUML**

- **Boundary:** CaseTrace and its checker
- **Actors:** Team member, Administrator, Organization owner, Case manager, Investigator, Forensic analyst, Outsider, Google
- **Actor generalization:** Administrator, Organization owner, Case manager, Investigator and Forensic analyst are kinds of Team member (Mermaid cannot show this clearly, so draw it in StarUML)
- **Use cases:** UC-01 to UC-14, as named above
- **Include:** UC-07 to UC-10, UC-08 to UC-10. The arrow points to the included use case.
- **Extend:** UC-11 to UC-01. The arrow points to the use case being extended. Condition: three wrong passwords within 15 minutes.
