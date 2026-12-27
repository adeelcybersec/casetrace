# Sequence diagram: login lock

How three wrong passwords within 15 minutes lock password login for one email.

```mermaid
sequenceDiagram
    actor P as Person
    participant A as allauth login
    participant K as Database cache
    participant DB as User table
    loop three wrong passwords within 15 minutes
        P->>A: email and wrong password
        A->>K: fewer than 3 failures for this email?
        K-->>A: yes
        A->>DB: compare the password hash
        DB-->>A: no match
        A->>K: keep this failure
        A-->>P: email or password is wrong
    end
    P->>A: email and right password
    A->>K: fewer than 3 failures for this email?
    K-->>A: no
    A-->>P: refused, too many tries
    Note over A,K: The password is not even compared
    Note over K: The lock ends 15 minutes after the first of the three failures
```
