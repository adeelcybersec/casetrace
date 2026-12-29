# CaseTrace: software requirements specification

**How to read the numbers**

| Prefix | Meaning |
|---|---|
| UR | User requirement, service |
| URC | User requirement, constraint |
| SR | System requirement, service |
| SC | System requirement, constraint |
| SEC | System requirement, constraint about security |
| US | User story, in `BACKLOG.md` |

A **service requirement** says what the system provides. A **constraint requirement** sets a limit or a rule on it.

**Words we use**

| Word | Meaning |
|---|---|
| Exhibit | One physical item, such as a phone. The screens call it an item. It has no hash. |
| Digital file | A file that belongs to an exhibit. It has a SHA-256 hash. |
| Outside file | A digital file too large to upload. A person types its hash. |
| Holder | The one person responsible for an exhibit now |
| Handover | A request to move an exhibit from its holder to a receiver |
| Custody entry | One numbered line in the record of a case |
| Custody chain | All custody entries of a case, each linked to the one before by its hash |
| Checkpoint | A signed note of how many entries the chain had and its last hash |
| Outcome | What finally happened to an exhibit: returned, kept or disposed of |

## 1. User requirements

### 1.1 Services

- **UR-01** People can log in with an email and password or with Google, and always reach the same account.
- **UR-02** An administrator can decide who may use the system.
- **UR-03** A team can open a case, choose its people and see its progress.
- **UR-04** A case manager can close a finished case, and reopen it with a reason.
- **UR-05** The team can record each physical item, with a photo, and what finally happened to it.
- **UR-06** The team can record digital files and find out whether a file has changed.
- **UR-07** A person can hand an item to someone else, who must agree to receive it.
- **UR-08** The team can see everything that happened to the evidence, in order, and whether that record was changed.
- **UR-09** Investigators can write notes while they work.
- **UR-10** Investigators and analysts can write a report that a different person checks.
- **UR-11** A case manager can give an outsider a signed copy of a closed case.
- **UR-12** An outsider can check that copy on their own computer.
- **UR-13** Each person can see what is waiting for them.
- **UR-14** Each team works apart from other teams, and its owner decides who joins. Added by CR-09.
- **UR-15** A team can plan its work as tasks with a priority and a deadline. Added by CR-09.
- **UR-16** An administrator can see who did what. Added by CR-09.
- **UR-17** People are told when something needs them. Added by CR-09.

### 1.2 Constraints

- **URC-1** Only people who belong to a case can see it.
- **URC-2** The system answers quickly in normal use.
- **URC-3** It works in common browsers, on computers and phones.
- **URC-4** People can use the main screens without a mouse.
- **URC-5** The custody record is protected against change, and a change to a signed record can be noticed.
- **URC-6** Nobody can approve their own work.
- **URC-7** Mistakes and failures never show private information.

## 2. System requirements

### 2.1 Services

| No. | The system shall ... | From |
|---|---|---|
| SR-01 | let a person sign up with an email and a password of at least 12 characters, save the email in lower case, and require the email to be verified before the first login. It shall ask for a name before the person can open a case or be added to one. | UR-01 |
| SR-02 | accept a Google login only when Google says the email is verified, and link it to the existing account with that email. If that account's email was verified, its password shall keep working. If it was not, its password shall be removed. | UR-01 |
| SR-03 | keep one account for one email. An account that began with Google shall get a password only through a link sent to its email. | UR-01 |
| SR-04 | refuse every password login for an email after three wrong passwords within 15 minutes, until 15 minutes have passed since the first of the three. | UR-01 |
| SR-05 | let an administrator list, add, edit, disable and enable accounts. It shall not offer a way to delete an account. Changed by CR-09: the organization owner now decides who opens cases (SR-45). | UR-02 |
| SR-06 | let the owner or a case manager of an organization create a case with a title and an authority, and optionally a description, category and priority. It shall give the case a unique number and make that person its case manager. Changed by CR-09. | UR-03 |
| SR-07 | let the case manager add people of the same organization who have a name, each with one role in that case: manager, investigator or analyst. It shall move the case from Draft to Open when the first investigator is added. Changed by CR-09. | UR-03 |
| SR-08 | list only the cases a person belongs to, and search them by number, title or serial number. | UR-03 |
| SR-09 | let the case manager close a case only when its report is approved, no handover is pending and every exhibit has an outcome. | UR-04 |
| SR-10 | let the case manager reopen an Approved or Closed case only with a written reason, and move it to Open. | UR-04 |
| SR-11 | let a case manager or investigator register an exhibit with its type (from a fixed list), make and model, serial number, source, condition, seal, storage place and photo. It shall number the exhibit and record that person as the first holder. Changed by CR-09. | UR-05 |
| SR-12 | let the holder record one outcome for an exhibit (returned, kept or disposed of) when no handover is pending. | UR-05 |
| SR-13 | accept a file from 1 byte to 500 MB, calculate its SHA-256 in small pieces, read the file back from storage and save the record only if both hashes match. | UR-06 |
| SR-14 | let a person type the SHA-256 of an outside file and show that CaseTrace did not calculate it. | UR-06 |
| SR-15 | compare a file's hash with the hash in its first custody entry, and record the result. | UR-06 |
| SR-16 | let the holder send an exhibit to another active member of the case with a purpose, and allow only one pending handover for each exhibit. | UR-07 |
| SR-17 | let only the receiver accept or reject a pending handover, let only the sender cancel it, and require a reason for a rejection. | UR-07 |
| SR-18 | change the holder only when the receiver accepts, and save the new holder and the custody entry in one transaction. | UR-07 |
| SR-19 | add a custody entry for every event listed in `02_DESIGN.md` section 5, numbered from 1 in each case and linked to the entry before it by its hash. | UR-08 |
| SR-20 | show the custody record to case members, and say whether it is unchanged or which entry is the first wrong one. It shall refuse to approve a report or close a case while the record is wrong. | UR-08 |
| SR-21 | let every member of an open case add a note, with an exhibit if they choose. Notes shall not be edited or deleted. Changed by CR-09. | UR-09 |
| SR-22 | let an investigator or analyst write a report version with a summary, method, findings and limits, and send it for review, which moves the case to In review. Changed by CR-09. | UR-10 |
| SR-23 | let the case manager approve a report or return it with a comment. An approved report shall move the case to Approved, and a returned one shall move it back to Open. Changed by CR-09. | UR-10 |
| SR-24 | refuse every change to an approved or returned report version. New work shall make a new version. | UR-10 |
| SR-25 | make a PDF when a report is approved, and record the PDF's hash in the custody entry. | UR-10 |
| SR-26 | sign and save a checkpoint when a report is approved and when a case is closed. | UR-11 |
| SR-27 | give the case manager of a closed case a ZIP file that holds the record, the approved PDF, the hash of every file in it, and a signature. | UR-11 |
| SR-28 | provide a separate checker that works without CaseTrace or internet and checks the signature, every file, the whole custody chain, every checkpoint, and that the evidence list and report match the chain. | UR-12 |
| SR-29 | make the checker answer in plain sentences, name the first wrong entry, warn when no key fingerprint was given, and say that an unchanged record is not proof of a true one. | UR-12 |
| SR-30 | show each person the handovers they must answer, the reports they must review or correct, and their open cases. | UR-13 |
| SR-31 | email the receiver once, without private details, when a handover has waited 24 hours, and say on the dashboard that it is late. Added in release 1.1 by CR-01. | UR-07 |
| SR-32 | Removed by CR-08. | UR-06 |
| SR-33 | Removed by CR-08. | UR-06 |
| SR-34 | Removed by CR-08. | UR-06 |
| SR-35 | Removed by CR-08. | UR-06 |
| SR-36 | Removed by CR-08. | UR-06 |
| SR-37 | Removed by CR-08. | UR-06 |
| SR-38 | Removed by CR-08. | UR-06 |
| SR-39 | Removed by CR-08. | UR-06 |
| SR-40 | Removed by CR-08. | UR-06 |
| SR-41 | Removed by CR-08. | UR-06 |
| SR-42 | name the next step on the page of a case. Added in release 1.5 by CR-07, kept after CR-08. | UR-06 |
| SR-43 | let a person with a name and no organization make one and become its only owner. A person shall belong to at most one organization. Added by CR-09. | UR-14 |
| SR-44 | let a person ask to join an organization and the owner accept with a role or refuse, and let the owner invite a person who then accepts or declines. Added by CR-09. | UR-14 |
| SR-45 | let only the owner change the role of a member (case manager or team member), and let only the owner and case managers open cases. Added by CR-09. | UR-14 |
| SR-46 | keep a description, category and priority for each case, and filter the case list by state, category and priority, refusing an unknown value. Added by CR-09. | UR-03 |
| SR-47 | list the evidence of all of a person's cases, with search and a type filter. Added by CR-09. | UR-05 |
| SR-48 | let the case manager or an investigator give a task, with a priority and a deadline, to an investigator or analyst of an open case. Only the assignee or the case manager shall change its status, method and tool. Added by CR-09. | UR-15 |
| SR-49 | record custody entries, task changes, report steps, account and organization changes, logins and logouts in an audit log. Only an administrator can read all of it; a member sees recent entries of their own cases on the dashboard. Added by CR-09. | UR-16 |
| SR-50 | make a notice when a person gets a task, a handover, a report to review or an answer on one, is added to a case, or has an organization request or invitation. It shall show unread notices and email them unless the person turned email off. Added by CR-09. | UR-17 |
| SR-51 | show on the dashboard figures, charts, tasks and recent activity taken only from the person's own cases. Added by CR-09. | UR-13 |

### 2.2 Constraints

| No. | Constraint | From |
|---|---|---|
| SC-01 | With 20 users at the same time, 95% of ordinary requests shall finish within 3 seconds. File uploads, file hash checks and exports are not ordinary requests. | URC-2 |
| SC-02 | The system shall work in the current Chrome, Edge and Firefox on Windows and Android. | URC-3 |
| SC-03 | Every main screen shall work by keyboard alone, with visible focus. | URC-4 |
| SC-04 | A photo of an exhibit shall be a JPEG or PNG file of at most 15 MB. | UR-05 |

### 2.3 Security constraints

These are explained in `05_SECURITY.md`.

| No. | Constraint | From |
|---|---|---|
| SEC-01 | The server shall check login, case membership, role and state for every request, and refuse whatever no rule allows. | URC-1 |
| SEC-02 | A person outside a case shall get the same 404 answer as for a case that does not exist. | URC-1 |
| SEC-03 | The database shall refuse to change or delete a custody entry. | URC-5 |
| SEC-04 | A person who wrote any version of a case's report shall not approve or return a report in that case. | URC-6 |
| SEC-05 | An error shall show a plain message and a reference number, never a stack trace. | URC-7 |
| SEC-06 | Logs shall not contain passwords, session keys, evidence content or report text. | URC-7 |
| SEC-07 | Stored files shall be private, have names made only of IDs, and be downloaded through a link that lasts 60 seconds. | URC-1 |
| SEC-08 | The signing key and the system's own passwords and secrets shall be kept outside the database and the repository. | URC-5 |
| SEC-09 | The server shall check the type, length, size and allowed values of every input. | URC-7 |
| SEC-10 | Passwords shall be stored only as Argon2 hashes. | URC-7 |
| SEC-11 | No organization shall see another one's people, cases or evidence, and only an owner shall see members' emails. Added by CR-09. | URC-1 |
| SEC-12 | No address shall change or delete an audit entry, and its summary shall hold no password, note text, report text or file content. Added by CR-09. | URC-7 |

## 3. One rule at three levels

| Level | For whom | The handover rule |
|---|---|---|
| Requirement (UR-07) | Customer | A person can hand an item to someone else, who must agree to receive it. |
| Specification (SR-18) | Developer and tester | The system shall change the holder only when the receiver accepts, and save the new holder and the custody entry in one transaction. |
| Design | Programmer | `accept_handover()` in `custody/handovers.py` locks the case row, checks that the handover is `PENDING` and that the user is the receiver, then calls `set_holder()` and `append_entry()` inside `transaction.atomic`. |

The first level says **what is needed**, the second says **exactly what must happen**, and the third says **how** we build it.

## 4. The handover rule in four notations

### 4.1 Natural language

An exhibit stays with its holder until the receiver accepts it. When the receiver accepts, the receiver becomes the holder and the custody record gets one new entry. If the receiver rejects or the sender cancels, the holder does not change.

### 4.2 Structured natural language

```text
WHEN a person answers a handover
  IF the person is not the receiver     THEN refuse: not allowed
  IF the handover is not Pending        THEN refuse: already answered
  IF the answer is Accept               THEN in one transaction
       set the handover to Accepted
       set the holder to the receiver
       add one custody entry
  IF the answer is Reject with a reason THEN
       set the handover to Rejected
       keep the holder
```

### 4.3 Sequence diagram

See `diagrams/04_sequence_handover.md`.

### 4.4 Mathematics

For an exhibit *x*: *holder(x)* is its holder, and *C* is the custody chain of its case, a sequence of length |*C*|. A handover *h* has *item(h)*, *from(h)*, *to(h)* and *state(h)*. A mark (′) means the value after the action.

**Always true (invariants)**

- At most one pending handover: ∀*x* : |{ *h* : *item(h)* = *x* ∧ *state(h)* = Pending }| ≤ 1
- Only the holder can be the sender: *state(h)* = Pending ⇒ *from(h)* = *holder(item(h))*

**Accept(h, p)**, where person *p* accepts handover *h*

- Before: *state(h)* = Pending ∧ *p* = *to(h)*
- After: *state′(h)* = Accepted ∧ *holder′(item(h))* = *to(h)* ∧ |*C′*| = |*C*| + 1
- Other exhibits keep their holders: ∀*y* ≠ *item(h)* : *holder′(y)* = *holder(y)*
- The old entries stay: ∀*i* ≤ |*C*| : *C′ᵢ* = *Cᵢ*

**Reject(h, p)**

- Before: *state(h)* = Pending ∧ *p* = *to(h)*
- After: *state′(h)* = Rejected ∧ *holder′* = *holder* ∧ *C′* = *C*

## 5. Structured descriptions of the six main functions

### 5.1 Open a case

| Part | Description |
|---|---|
| Function | Open a case |
| Inputs | Title, authority, description, category, priority, investigators (optional), analysts (optional) |
| Source | New case screen |
| Outputs | Case number and case page |
| Destination | Case tables, custody chain |
| Action | Create the case, number it, make the user its case manager, add the chosen people and tell them. If there is an investigator, move it to Open. Add the first custody entry. |
| Requires | The owner or a case manager of an organization, with a name |
| Precondition | The user is logged in |
| Postcondition | The case exists with exactly one case manager and one custody entry |
| Side effects | The case appears on the dashboards of its members |

### 5.2 Register evidence

| Part | Description |
|---|---|
| Function | Register an exhibit |
| Inputs | Type, make and model, serial number, source, condition, seal, storage place, photo |
| Source | Register evidence screen |
| Outputs | Exhibit number, such as E01 |
| Destination | Evidence tables, file storage, custody chain |
| Action | Check the input, store the photo, read it back, compare hashes, save the exhibit and photo, and add two custody entries |
| Requires | Role of case manager or investigator |
| Precondition | The case is Open |
| Postcondition | The exhibit exists and the user is its holder |
| Side effects | If saving fails, the stored photo is removed |

### 5.3 Hand over an exhibit

| Part | Description |
|---|---|
| Function | Send a handover and answer it |
| Inputs | Receiver and purpose; then the answer, and a reason if it is rejected |
| Source | Evidence screen (sender), handover screen (receiver) |
| Outputs | New holder and custody entry number |
| Destination | Handover table, exhibit table, custody chain |
| Action | Save a pending handover. When the receiver accepts, change the holder and add a custody entry together. |
| Requires | The sender is the holder; the receiver is another active member |
| Precondition | The case is Open, In review or Approved. The exhibit has no outcome and no pending handover. |
| Postcondition | Accepted: the receiver is the holder. Rejected or cancelled: the holder is the same as before. |
| Side effects | The receiver gets a notice and sees the request on their dashboard |

### 5.4 Review a report

| Part | Description |
|---|---|
| Function | Approve or return a report version |
| Inputs | Decision; a comment if it is returned |
| Source | Review report screen |
| Outputs | Report state; a PDF if approved |
| Destination | Report tables, case state, file storage, custody chain, checkpoint table |
| Action | Open: check the chain and show the result. Approve: check the chain again, make the PDF, add a custody entry with its hash and sign a checkpoint. Return: save the comment and move the case to Open. |
| Requires | Role of case manager; the user wrote no version of this report |
| Precondition | The report version and the case are In review |
| Postcondition | The version is Approved or Returned and can never change |
| Side effects | The author gets a notice. After a return, the author sees a task on the dashboard |

### 5.5 Close and export a case

| Part | Description |
|---|---|
| Function | Close a case and make the signed file |
| Inputs | The case manager's confirmation |
| Source | Close and export screen |
| Outputs | ZIP file and key fingerprint |
| Destination | Case state, custody chain, checkpoint table, the case manager's computer |
| Action | Check the closing conditions and the chain, add a custody entry, sign a checkpoint, set the case to Closed, then build and sign the ZIP |
| Requires | Role of case manager |
| Precondition | The case is Approved, no handover is pending, and every exhibit has an outcome |
| Postcondition | The case is Closed and has a closing checkpoint |
| Side effects | No one can add to the case until it is reopened |

### 5.6 Check an exported file

| Part | Description |
|---|---|
| Function | Check an exported file offline |
| Inputs | ZIP file and, if known, the key fingerprint |
| Source | The outsider's computer |
| Outputs | Plain sentences saying what is right and what is wrong |
| Destination | The screen |
| Action | Compare the fingerprint; check the signature, each file's hash, each custody entry and each checkpoint; compare the evidence list and report with the chain |
| Requires | Python and the `cryptography` package |
| Precondition | The file can be opened as a ZIP |
| Postcondition | Unchanged file: says so. Changed file: names the first wrong entry or file. |
| Side effects | None. It writes nothing. |

## 6. Use cases

**System boundary:** the CaseTrace web application and the checker. Google, email, file storage and the forensic tools are outside it.

| Actor | Who |
|---|---|
| Team member | Anyone with an account |
| Administrator | Team member who manages accounts |
| Case manager, Investigator, Forensic analyst | Team members, by their role in one case |
| Organization owner | Team member who made the organization |
| Outsider | A lawyer or examiner without an account |
| Google | Outside system that confirms a person's email |

| No. | Use case | Actor |
|---|---|---|
| UC-01 | Log in | Team member, Google |
| UC-02 | Manage accounts | Administrator |
| UC-03 | Open a case | Team member who is allowed to |
| UC-04 | Register evidence | Case manager, Investigator |
| UC-05 | Hand over an exhibit | The holder and the receiver |
| UC-06 | Write a report | Investigator, Forensic analyst |
| UC-07 | Review a report | Case manager |
| UC-08 | Close and export a case | Case manager |
| UC-09 | Check an exported file | Outsider |
| UC-10 | Check the custody chain | Part of UC-07 and UC-08 |
| UC-11 | Lock password login | Part of UC-01 in one condition |
| UC-12 | Manage an organization | Organization owner; a person who joins |
| UC-13 | Plan and do tasks | Case manager, Investigator, Forensic analyst |
| UC-14 | Read the audit log | Administrator |

- **Include:** UC-07 and UC-08 both *include* UC-10. The chain is checked **every time** a report is opened for review or a case is closed.
- **Extend:** UC-11 *extends* UC-01. It happens **only** when there were three wrong passwords within 15 minutes. UC-01 is complete without it.

The diagram is `diagrams/02_use_case.md`.

## 7. User stories

The stories, with priority, estimate and acceptance conditions, are in `BACKLOG.md`.

## 8. Traceability

Every name below exists in the code. All test files are in `backend/tests/`, except those marked *front end* or *manual*.

| User req. | System req. | Story | Code | Test |
|---|---|---|---|---|
| UR-01 | SR-01 | US-02 | allauth settings, `accounts/models.py` | `test_accounts.py`: `test_password_shorter_than_12_is_refused`, `test_unverified_email_cannot_log_in`, `test_person_without_name_cannot_join_case` |
| UR-01 | SR-02 | US-03 | allauth settings | `test_core.py`: `test_google_joins_verified_account_and_keeps_password`, `test_google_wipes_password_set_before_email_was_verified`, `test_unverified_google_email_never_joins` |
| UR-01 | SR-03 | US-03 | allauth settings, `accounts/models.py` | `test_core.py`: `test_google_first_user_can_add_password_by_emailed_link` |
| UR-01 | SR-04 | US-04 | allauth settings | `test_core.py`: `test_three_wrong_passwords_lock_the_account`; `test_accounts.py`: `test_two_wrong_passwords_do_not_lock` |
| UR-02 | SR-05 | US-05 | `accounts/services.py` | `test_accounts.py`: `test_disabled_user_cannot_log_in`, `test_account_cannot_be_deleted` |
| UR-03 | SR-06 | US-06 | `cases/services.py` `open_case` | `test_cases.py`: `test_creator_becomes_manager`, `test_user_without_permission_cannot_open_case` |
| UR-03 | SR-07 | US-07 | `cases/services.py` `add_member` | `test_cases.py`: `test_first_investigator_opens_the_case`, `test_only_manager_adds_people` |
| UR-03 | SR-08 | US-08 | `cases/filters.py`, `cases/dashboard.py` `cases_of` | `test_cases.py`: `test_list_shows_only_my_cases`, `test_search_finds_number_and_title`, `test_search_treats_sql_as_text`; `test_evidence.py`: `test_search_finds_serial_number` |
| UR-04 | SR-09 | US-25 | `export/services.py` `close_case` | `test_export.py`: `test_case_with_pending_handover_cannot_close`, `test_case_with_item_without_outcome_cannot_close` |
| UR-04 | SR-10 | US-25 | `cases/services.py` `reopen_case` | `test_cases.py`: `test_reopen_needs_a_reason` |
| UR-05 | SR-11 | US-10 | `evidence/services.py` `register_exhibit` | `test_evidence.py`: `test_person_who_registers_is_first_holder` |
| UR-05 | SR-12 | US-20 | `evidence/services.py` `record_outcome` | `test_handover.py`: `test_only_holder_records_outcome` |
| UR-06 | SR-13 | US-11 | `evidence/services.py` `add_file` | `test_evidence.py`: `test_file_size_limits`, `test_damaged_upload_is_not_saved` |
| UR-06 | SR-14 | US-12 | `evidence/services.py` `add_outside_file` | `test_evidence.py`: `test_typed_hash_is_marked_as_typed` |
| UR-06 | SR-15 | US-13 | `evidence/services.py` `check_hash` | `test_evidence.py`: `test_hash_check_uses_first_custody_entry` |
| UR-07 | SR-16 | US-15 | `custody/handovers.py` `send_handover` | `test_handover.py`: `test_only_holder_can_send`, `test_second_pending_handover_is_refused` |
| UR-07 | SR-17 | US-16, US-17 | `custody/handovers.py` | `test_handover.py`: `test_only_receiver_can_answer`, `test_reject_needs_a_reason`, `test_only_sender_can_cancel` |
| UR-07 | SR-18 | US-16 | `custody/handovers.py` `accept_handover` | `test_handover.py`: `test_holder_changes_only_after_accept`, `test_two_accepts_at_once_make_one_entry` |
| UR-08 | SR-19 | US-09 | `custody/services.py` `append_entry` | `test_core.py`: `test_fifty_parallel_writers_make_one_chain` |
| UR-08 | SR-20 | US-18 | `custody/services.py` `verify_chain`, `export/checkpoints.py` `check_record`, `export/comparison.py` | `test_custody.py`: `test_changed_entry_is_named`; `test_review_faults.py`: `test_3_changed_table_stops_approval`; `test_export.py`: `test_case_page_finds_removed_last_entry`, `test_case_with_changed_record_cannot_close` |
| UR-09 | SR-21 | US-21 | `cases/services.py` `add_note` | `test_cases.py`: `test_analyst_can_add_note` |
| UR-10 | SR-22 | US-22 | `reports/services.py` `save_draft`, `send_for_review` | `test_reports.py`: `test_empty_report_cannot_be_sent` |
| UR-10 | SR-23 | US-23 | `reports/services.py` `approve_report`, `return_report` | `test_reports.py`: `test_returned_report_reopens_the_case`, `test_return_needs_a_comment` |
| UR-10 | SR-24 | US-22 | `reports/services.py` `start_version` | `test_reports.py`: `test_approved_report_cannot_change` |
| UR-10 | SR-25 | US-23 | `reports/pdf.py` | `test_reports.py`: `test_pdf_hash_is_in_custody_entry` |
| UR-11 | SR-26 | US-24 | `export/checkpoints.py` | `test_export.py`: `test_checkpoint_finds_rebuilt_chain` |
| UR-11 | SR-27 | US-26 | `export/services.py` `build_export` | `test_export.py`: `test_only_lead_of_closed_case_can_export` |
| UR-12 | SR-28 | US-27 | `verifier/verify.py` | `test_verifier.py`: `test_edited_entry_is_found`, `test_deleted_entry_is_found`, `test_added_entry_is_found`, `test_reordered_entries_are_found`, `test_removed_last_entry_is_found`, `test_changed_report_is_found`, `test_changed_evidence_list_is_found`, `test_replaced_key_is_found`, `test_rebuilt_chain_is_found` |
| UR-12 | SR-29 | US-27 | `verifier/verify.py` | `test_verifier.py`: `test_missing_fingerprint_gives_warning` |
| UR-13 | SR-30 | US-19 | `cases/dashboard.py` | `test_handover.py`: `test_dashboard_shows_only_my_tasks` |
| UR-07 | SR-31 | US-28 | `custody/handovers.py` `send_reminders`, `cases/dashboard.py` | `test_reminders.py`: `test_reminder_is_sent_after_24_hours`, `test_reminder_is_sent_once_and_only_to_the_receiver`, `test_reminder_names_no_private_details` |
| UR-06 | SR-32 to SR-41 | US-29 to US-33 | Removed by CR-08 | Removed by CR-08 |
| UR-06 | SR-42 | US-33 | `CasePage.tsx` `nextStep` | No automatic test |
| UR-14 | SR-43 | CR-09 | `organizations/services.py` `create_organization` | `test_organizations.py`: `test_the_person_who_makes_an_organization_owns_it` |
| UR-14 | SR-44 | CR-09 | `organizations/services.py` `request_to_join`, `accept_request`, `invite`, `answer_invitation` | `test_organizations.py`: `test_a_new_person_asks_and_the_owner_accepts_with_a_role`, `test_the_owner_can_refuse`, `test_the_owner_invites_and_only_the_invited_person_answers`, `test_an_invitation_can_be_declined` |
| UR-14 | SR-45 | CR-09 | `organizations/services.py` `change_role`, `can_open_cases` | `test_organizations.py`: `test_only_the_owner_answers_requests_and_changes_roles`, `test_only_an_owner_or_case_manager_opens_cases` |
| UR-03 | SR-46 | CR-09 | `cases/models.py`, `cases/filters.py` | `test_cases.py`: `test_new_case_keeps_description_category_and_priority`, `test_wrong_category_or_priority_is_refused`, `test_cases_can_be_filtered` |
| UR-05 | SR-47 | CR-09 | `evidence/views.py` `EvidenceList`, `evidence/filters.py` | `test_evidence.py`: `test_evidence_list_shows_only_my_cases`, `test_search_finds_serial_number`, `test_type_must_come_from_the_list` |
| UR-15 | SR-48 | CR-09 | `tasks/services.py` `create_task`, `update_task` | `test_tasks.py`: `test_manager_gives_a_task_to_the_analyst`, `test_analyst_cannot_plan_tasks`, `test_task_goes_only_to_a_worker_of_the_case`, `test_assignee_records_method_and_tool_and_finishes`, `test_only_assignee_or_manager_moves_a_task`, `test_tasks_of_a_closed_case_do_not_change` |
| UR-16 | SR-49 | CR-09 | `audit/services.py` `record`, `audit/apps.py` | `test_audit.py`: `test_custody_entries_and_tasks_are_recorded`, `test_login_and_logout_are_recorded`, `test_only_an_administrator_reads_the_log`, `test_the_log_has_pages` |
| UR-17 | SR-50 | CR-09 | `notifications/services.py` `notify` | `test_notifications.py`: `test_people_added_to_a_case_are_told_but_not_the_manager`, `test_a_task_and_a_handover_tell_the_person`, `test_reading_marks_only_my_own_notices`, `test_email_follows_the_profile_switch`, `test_pages_and_marking_chosen_notices` |
| UR-13 | SR-51 | CR-09 | `cases/dashboard.py` `overview` | `test_cases.py`: `test_dashboard_counts_only_my_cases`; *front end* `App.test.tsx`: "shows the figures and the charts with their numbers" |
| URC-2 | SC-01 | US-26 | whole system | *manual*: timed run with 20 users, before release 1.0 |
| URC-3 | SC-02 | US-01 | `frontend/src/` | *manual*: browser checklist |
| URC-4 | SC-03 | US-01 | `frontend/src/` | *manual*: keyboard checklist |
| UR-05 | SC-04 | US-10 | `evidence/services.py` | `test_evidence.py`: `test_photo_type_and_size_are_checked` |
| URC-1 | SEC-01 | US-07 | `cases/permissions.py` | `test_access.py`: `test_every_address_for_every_role` |
| URC-1 | SEC-02 | US-07 | `cases/permissions.py` | `test_access.py`: `test_outsider_gets_404` |
| URC-5 | SEC-03 | US-09 | `custody/migrations/0002_append_only.py` | `test_core.py`: `test_custody_rows_are_append_only` |
| URC-6 | SEC-04 | US-23 | `reports/services.py` `approve_report` | `test_reports.py`: `test_author_cannot_approve_own_report` |
| URC-7 | SEC-05 | US-02 | `config/errors.py` | `test_access.py`: `test_error_shows_reference_not_trace` |
| URC-7 | SEC-06 | US-02 | `config/settings.py` | `test_accounts.py`: `test_password_is_not_logged` |
| URC-1 | SEC-07 | US-14 | `evidence/storage.py` | `test_evidence.py`: `test_link_expires_after_60_seconds`, `test_object_name_has_only_ids` |
| URC-5 | SEC-08 | US-24 | `export/signing.py`, `config/settings.py` | `test_export.py`: `test_signing_key_is_not_in_database`; Semgrep secrets check in CI |
| URC-7 | SEC-09 | US-10 | serializers in each app | `test_evidence.py`: `test_bad_input_is_refused` |
| URC-7 | SEC-10 | US-02 | `config/settings.py` | `test_accounts.py`: `test_password_is_stored_as_argon2` |
| URC-1 | SEC-11 | CR-09 | `organizations/services.py`, `accounts/views.py` `people` | `test_organizations.py`: `test_no_organization_sees_another_ones_people_or_cases`, `test_only_the_owner_sees_the_emails_of_members`, `test_the_list_of_organizations_holds_only_names` |
| URC-7 | SEC-12 | CR-09 | `audit/` | `test_audit.py`: `test_nobody_can_change_the_log` |

The whole story in section 2 of the build specification is one system test: `test_story.py`, `test_stolen_phone_story`.
