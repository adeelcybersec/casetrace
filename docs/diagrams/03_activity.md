# Activity diagram

The whole life of one case, from opening to the outsider's check.

```mermaid
flowchart TD
    start(( )) --> open["Case manager opens the case<br/>and adds people"]
    open --> plan["Manager or investigator<br/>gives tasks"]
    plan --> register["Investigator registers<br/>the exhibit and photo"]
    register --> send["Holder sends a handover"]
    send --> accept{"Receiver accepts?"}
    accept -->|"no"| send
    accept -->|"yes"| work["Receiver works with outside tools,<br/>adds files and notes,<br/>updates the task"]
    work --> write["Investigator or analyst writes<br/>a report version"]
    write --> review{"Case manager approves?"}
    review -->|"no, with a comment"| write
    review -->|"yes"| outcome["Holder records<br/>each outcome"]
    outcome --> close["Case manager closes the case<br/>and exports the file"]
    close --> check["Outsider checks the file"]
    check --> stop((( )))
```
