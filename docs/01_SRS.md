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
- **UR-04** A case lead can close a finished case, and reopen it with a reason.
- **UR-05** The team can record each physical item, with a photo, and what finally happened to it.
- **UR-06** The team can record digital files and find out whether a file has changed.
- **UR-07** A person can hand an item to someone else, who must agree to receive it.
- **UR-08** The team can see everything that happened to the evidence, in order, and whether that record was changed.
- **UR-09** Investigators can write notes while they work.
- **UR-10** Investigators can write a report that a different person checks.
- **UR-11** A case lead can give an outsider a signed copy of a closed case.
- **UR-12** An outsider can check that copy on their own computer.
- **UR-13** Each person can see what is waiting for them.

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
| SR-05 | let an administrator list, add, edit, disable and enable accounts, and allow a person to open cases. It shall not offer a way to delete an account. | UR-02 |
| SR-06 | let a person who is allowed to open cases create one with a title and an authority. It shall give the case a unique number and make that person the case lead. | UR-03 |
| SR-07 | let the case lead add people who have a name, each with one role in that case. The lead may add another lead. It shall move the case from Draft to Open when the first investigator is added. | UR-03 |
| SR-08 | list only the cases a person belongs to, and search them by number, title or serial number. | UR-03 |
| SR-09 | let the case lead close a case only when its report is approved, no handover is pending and every exhibit has an outcome. | UR-04 |
| SR-10 | let the case lead reopen an Approved or Closed case only with a written reason, and move it to Open. | UR-04 |
| SR-11 | let a case lead or investigator register an exhibit with its type, make and model, serial number, source, condition, seal, storage place and photo. It shall number the exhibit and record that person as the first holder. | UR-05 |
| SR-12 | let the holder record one outcome for an exhibit (returned, kept or disposed of) when no handover is pending. | UR-05 |
| SR-13 | accept a file from 1 byte to 500 MB, calculate its SHA-256 in small pieces, read the file back from storage and save the record only if both hashes match. | UR-06 |
| SR-14 | let a person type the SHA-256 of an outside file and show that CaseTrace did not calculate it. | UR-06 |
| SR-15 | compare a file's hash with the hash in its first custody entry, and record the result. | UR-06 |
| SR-16 | let the holder send an exhibit to another active member of the case with a purpose, and allow only one pending handover for each exhibit. | UR-07 |
| SR-17 | let only the receiver accept or reject a pending handover, let only the sender cancel it, and require a reason for a rejection. | UR-07 |
| SR-18 | change the holder only when the receiver accepts, and save the new holder and the custody entry in one transaction. | UR-07 |
| SR-19 | add a custody entry for every event listed in `02_DESIGN.md` section 5, numbered from 1 in each case and linked to the entry before it by its hash. | UR-08 |
| SR-20 | show the custody record to case members, and say whether it is unchanged or which entry is the first wrong one. It shall refuse to approve a report or close a case while the record is wrong. | UR-08 |
| SR-21 | let a case lead or investigator add a note, with an exhibit if they choose. Notes shall not be edited or deleted. | UR-09 |
| SR-22 | let a case lead or investigator write a report version with a summary, method, findings and limits, and send it for review, which moves the case to In review. | UR-10 |
| SR-23 | let a reviewer approve a report or return it with a comment. An approved report shall move the case to Approved, and a returned one shall move it back to Open. | UR-10 |
| SR-24 | refuse every change to an approved or returned report version. New work shall make a new version. | UR-10 |
| SR-25 | make a PDF when a report is approved, and record the PDF's hash in the custody entry. | UR-10 |
| SR-26 | sign and save a checkpoint when a report is approved and when a case is closed. | UR-11 |
| SR-27 | give the case lead of a closed case a ZIP file that holds the record, the approved PDF, the hash of every file in it, and a signature. | UR-11 |
| SR-28 | provide a separate checker that works without CaseTrace or internet and checks the signature, every file, the whole custody chain, every checkpoint, and that the evidence list and report match the chain. | UR-12 |
| SR-29 | make the checker answer in plain sentences, name the first wrong entry, warn when no key fingerprint was given, and say that an unchanged record is not proof of a true one. | UR-12 |
| SR-30 | show each person the handovers they must answer, the reports they must review or correct, and their open cases. | UR-13 |
| SR-31 | email the receiver once, without private details, when a handover has waited 24 hours, and say on the dashboard that it is late. Added in release 1.1 by CR-01. | UR-07 |
| SR-32 | examine a stored file or disk image on a copy with the recorded hash, show its present and deleted files with their hash, kind, times and alerts, and record the hash of the result. Added in release 1.2 by CR-04. | UR-06 |
| SR-33 | recover a file from an examined disk image as new evidence, and record where it came from. Added in release 1.2 by CR-04. | UR-06 |
| SR-34 | explain emails, browser histories, Windows event logs and Office macros that are inside examined evidence, with alerts and MITRE ATT&CK numbers. Added in release 1.3 by CR-05. | UR-06 |
| SR-35 | search for words inside a stored file or disk image, also in deleted files. Added in release 1.3 by CR-05. | UR-06 |
| SR-36 | show everything that the examined files of a case tell in one timeline. Added in release 1.3 by CR-05. | UR-06 |
| SR-37 | list the addresses, sites and suspicious hashes of a case, and show which also appear in other cases of the same person. Added in release 1.3 by CR-05. | UR-06 |
| SR-38 | list the stored files of a person's cases with the state of their examination, and examine a new file in one step. Added in release 1.4 by CR-06. | UR-06 |
| SR-39 | let a person who may open cases make invented demo cases. Added in release 1.4 by CR-06. | UR-06 |
| SR-40 | examine a file without a case, show the findings at once, and save nothing. Added in release 1.5 by CR-07. | UR-06 |
| SR-41 | let a person save a checked file to an item, and lead them to the form for a case or an item if they have none. Added in release 1.5 by CR-07. | UR-06 |
| SR-42 | name the next step on the page of a case. Added in release 1.5 by CR-07. | UR-06 |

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
| Inputs | Title, authority, investigators (optional), reviewers (optional) |
| Source | New case screen |
| Outputs | Case number and case page |
| Destination | Case tables, custody chain |
| Action | Create the case, number it, make the user its lead and add the chosen people. If there is an investigator, move it to Open. Add the first custody entry. |
| Requires | An account that has a name and is allowed to open cases |
| Precondition | The user is logged in |
| Postcondition | The case exists with exactly one lead and one custody entry |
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
| Requires | Role of case lead or investigator |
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
| Side effects | The receiver sees the request on their dashboard |

### 5.4 Review a report

| Part | Description |
|---|---|
| Function | Approve or return a report version |
| Inputs | Decision; a comment if it is returned |
| Source | Review report screen |
| Outputs | Report state; a PDF if approved |
| Destination | Report tables, case state, file storage, custody chain, checkpoint table |
| Action | Open: check the chain and show the result. Approve: check the chain again, make the PDF, add a custody entry with its hash and sign a checkpoint. Return: save the comment and move the case to Open. |
| Requires | Role of reviewer; the user wrote no version of this report |
| Precondition | The report version and the case are In review |
| Postcondition | The version is Approved or Returned and can never change |
| Side effects | After a return, the author sees a task on the dashboard |

### 5.5 Close and export a case

| Part | Description |
|---|---|
| Function | Close a case and make the signed file |
| Inputs | The lead's confirmation |
| Source | Close and export screen |
| Outputs | ZIP file and key fingerprint |
| Destination | Case state, custody chain, checkpoint table, the lead's computer |
| Action | Check the closing conditions and the chain, add a custody entry, sign a checkpoint, set the case to Closed, then build and sign the ZIP |
| Requires | Role of case lead |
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
| Case lead, Investigator, Reviewer | Team members, by their role in one case |
| Outsider | A lawyer or examiner without an account |
| Google | Outside system that confirms a person's email |

| No. | Use case | Actor |
|---|---|---|
| UC-01 | Log in | Team member, Google |
| UC-02 | Manage accounts | Administrator |
| UC-03 | Open a case | Team member who is allowed to |
| UC-04 | Register evidence | Case lead, Investigator |
| UC-05 | Hand over an exhibit | The holder and the receiver |
| UC-06 | Write a report | Case lead, Investigator |
| UC-07 | Review a report | Reviewer |
| UC-08 | Close and export a case | Case lead |
| UC-09 | Check an exported file | Outsider |
| UC-10 | Check the custody chain | Part of UC-07 and UC-08 |
| UC-11 | Lock password login | Part of UC-01 in one condition |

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
| UR-03 | SR-06 | US-06 | `cases/services.py` `open_case` | `test_cases.py`: `test_creator_becomes_lead`, `test_user_without_permission_cannot_open_case` |
| UR-03 | SR-07 | US-07 | `cases/services.py` `add_member` | `test_cases.py`: `test_first_investigator_opens_the_case`, `test_only_lead_adds_people` |
| UR-03 | SR-08 | US-08 | `cases/views.py` | `test_cases.py`: `test_list_shows_only_my_cases`, `test_search_finds_serial_number`, `test_search_treats_sql_as_text` |
| UR-04 | SR-09 | US-25 | `export/services.py` `close_case` | `test_export.py`: `test_case_with_pending_handover_cannot_close`, `test_case_with_item_without_outcome_cannot_close` |
| UR-04 | SR-10 | US-25 | `cases/services.py` `reopen_case` | `test_cases.py`: `test_reopen_needs_a_reason` |
| UR-05 | SR-11 | US-10 | `evidence/services.py` `register_exhibit` | `test_evidence.py`: `test_person_who_registers_is_first_holder` |
| UR-05 | SR-12 | US-20 | `evidence/services.py` `record_outcome` | `test_evidence.py`: `test_only_holder_records_outcome` |
| UR-06 | SR-13 | US-11 | `evidence/services.py` `add_file` | `test_evidence.py`: `test_file_size_limits`, `test_damaged_upload_is_not_saved` |
| UR-06 | SR-14 | US-12 | `evidence/services.py` `add_outside_file` | `test_evidence.py`: `test_typed_hash_is_marked_as_typed` |
| UR-06 | SR-15 | US-13 | `evidence/services.py` `check_hash` | `test_evidence.py`: `test_hash_check_uses_first_custody_entry` |
| UR-07 | SR-16 | US-15 | `custody/handovers.py` `send_handover` | `test_handover.py`: `test_only_holder_can_send`, `test_second_pending_handover_is_refused` |
| UR-07 | SR-17 | US-16, US-17 | `custody/handovers.py` | `test_handover.py`: `test_only_receiver_can_answer`, `test_reject_needs_a_reason`, `test_only_sender_can_cancel` |
| UR-07 | SR-18 | US-16 | `custody/handovers.py` `accept_handover` | `test_handover.py`: `test_holder_changes_only_after_accept`, `test_two_accepts_at_once_make_one_entry` |
| UR-08 | SR-19 | US-09 | `custody/services.py` `append_entry` | `test_core.py`: `test_fifty_parallel_writers_make_one_chain` |
| UR-08 | SR-20 | US-18 | `custody/services.py` `verify_chain`, `export/checkpoints.py` `check_record`, `export/comparison.py` | `test_custody.py`: `test_changed_entry_is_named`; `test_review_faults.py`: `test_3_changed_table_stops_approval`; `test_export.py`: `test_case_page_finds_removed_last_entry`, `test_case_with_changed_record_cannot_close` |
| UR-09 | SR-21 | US-21 | `cases/services.py` `add_note` | `test_cases.py`: `test_reviewer_cannot_add_note` |
| UR-10 | SR-22 | US-22 | `reports/services.py` `save_draft`, `send_for_review` | `test_reports.py`: `test_empty_report_cannot_be_sent` |
| UR-10 | SR-23 | US-23 | `reports/services.py` `approve_report`, `return_report` | `test_reports.py`: `test_returned_report_reopens_the_case`, `test_return_needs_a_comment` |
| UR-10 | SR-24 | US-22 | `reports/services.py` `start_version` | `test_reports.py`: `test_approved_report_cannot_change` |
| UR-10 | SR-25 | US-23 | `reports/pdf.py` | `test_reports.py`: `test_pdf_hash_is_in_custody_entry` |
| UR-11 | SR-26 | US-24 | `export/checkpoints.py` | `test_export.py`: `test_checkpoint_finds_rebuilt_chain` |
| UR-11 | SR-27 | US-26 | `export/services.py` `build_export` | `test_export.py`: `test_only_lead_of_closed_case_can_export` |
| UR-12 | SR-28 | US-27 | `verifier/verify.py` | `test_verifier.py`: `test_edited_entry_is_found`, `test_deleted_entry_is_found`, `test_added_entry_is_found`, `test_reordered_entries_are_found`, `test_removed_last_entry_is_found`, `test_changed_report_is_found`, `test_changed_evidence_list_is_found`, `test_replaced_key_is_found`, `test_rebuilt_chain_is_found` |
| UR-12 | SR-29 | US-27 | `verifier/verify.py` | `test_verifier.py`: `test_missing_fingerprint_gives_warning` |
| UR-13 | SR-30 | US-19 | `cases/dashboard.py` | `test_cases.py`: `test_dashboard_shows_only_my_tasks` |
| UR-07 | SR-31 | US-28 | `custody/handovers.py` `send_reminders`, `cases/dashboard.py` | `test_reminders.py`: `test_reminder_is_sent_after_24_hours`, `test_reminder_is_sent_once_and_only_to_the_receiver`, `test_reminder_names_no_private_details` |
| UR-06 | SR-32 | US-29 | `evidence/examination.py` `examine_file` | `test_examination.py`: `test_image_lists_present_and_deleted_files`, `test_disguised_program_and_rule_give_alerts`, `test_result_is_in_the_custody_record`, `test_changed_result_is_noticed` |
| UR-06 | SR-33 | US-29 | `evidence/examination.py` `recover_file` | `test_examination.py`: `test_deleted_file_is_recovered_as_evidence` |
| UR-06 | SR-34 | US-30 | `evidence/examiner/examine.py` `report_of` | `test_findings.py`: `test_phishing_signs_are_named`, `test_browser_history_is_read`, `test_real_windows_log_is_read`, `test_real_hayabusa_finds_the_new_administrator`, `test_macro_that_starts_by_itself_is_the_stronger_alert` |
| UR-06 | SR-35 | US-30 | `evidence/examination.py` `search_file` | `test_examination.py`: `test_search_finds_words_in_a_deleted_file` |
| UR-06 | SR-36 | US-31 | `evidence/timeline.py` `case_timeline` | `test_findings.py`: `test_timeline_joins_all_files_in_order` |
| UR-06 | SR-37 | US-31 | `evidence/indicators.py` `linked_indicators` | `test_findings.py`: `test_indicator_links_only_cases_of_this_person` |
| UR-06 | SR-38 | US-32 | `evidence/overview.py` `files_to_examine` | `test_overview.py`: `test_new_file_is_listed_without_a_result`, `test_only_own_cases_and_only_items_where_work_is_allowed` |
| UR-06 | SR-39 | US-32 | `evidence/demo.py` `make_demo` | `test_overview.py`: `test_demo_shows_findings_and_a_link_between_two_cases` |
| UR-06 | SR-40 | US-33 | `evidence/quick_check.py` `check_upload` | `test_quick_check.py`: `test_person_without_a_case_gets_the_findings`, `test_nothing_is_saved` |
| UR-06 | SR-41 | US-33 | `CheckedFile.tsx`, `evidence/overview.py` `open_cases` | `App.test.tsx`: "the checked file waits while a person opens another page, and can then be saved"; `test_quick_check.py`: `test_open_cases_are_offered_only_to_people_who_work_in_them` |
| UR-06 | SR-42 | US-33 | `CasePage.tsx` `nextStep` | `App.test.tsx`: "the next step of a new case" |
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

The whole story in section 2 of the build specification is one system test: `test_story.py`, `test_stolen_phone_story`.
