# Activity diagram

The whole life of one case, from opening to the outsider's check.

```mermaid
flowchart TD
    start(( )) --> open["Lead opens the case<br/>and adds people"]
    open --> register["Investigator registers<br/>the exhibit and photo"]
    register --> send["Holder sends a handover"]
    send --> accept{"Receiver accepts?"}
    accept -->|"no"| send
    accept -->|"yes"| work["Receiver examines the exhibit,<br/>adds files and notes"]
    work --> write["Investigator writes<br/>a report version"]
    write --> review{"Reviewer approves?"}
    review -->|"no, with a comment"| write
    review -->|"yes"| outcome["Holder records<br/>each outcome"]
    outcome --> close["Lead closes the case<br/>and exports the file"]
    close --> check["Outsider checks the file"]
    check --> stop((( )))
```
