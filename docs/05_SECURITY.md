# CaseTrace: security

Every defence below is built, and every test named here exists in `backend/tests` or the front end. Test results are in `06_TEST_REPORT.md`.

## 1. What we protect

| Asset | Why it matters |
|---|---|
| Custody chain | If it can be changed quietly, the product has no purpose |
| Evidence files and reports | They are private and may name people |
| Accounts | A stolen account can act in another person's name |
| Each team's data | Another organization must not learn about its people or cases |
| Signing key | Whoever has it can sign a false record |

## 2. Who might attack

- **A stranger** on the internet, without an account.
- **A team member** outside the case or the organization, or inside it with the wrong role.
- **A person with access to the database**, such as a technician.
- **Someone who receives the exported file** and changes it before passing it on.

## 3. Threats (STRIDE)

S is spoofing, T is tampering, R is repudiation, I is information disclosure, D is denial of service, and E is elevation of privilege.

| No. | Type | Threat | Defence | Test | Req. |
|---|---|---|---|---|---|
| T-01 | S | A stranger guesses a password | Lock after three wrong passwords; Argon2 | `test_three_wrong_passwords_lock_the_account` | SR-04, SEC-10 |
| T-02 | S | A stranger makes an account in another person's name | Nobody can sign up; only an administrator makes accounts (CR-10) | `test_nobody_can_sign_up_or_ask_for_an_email` | SR-01 |
| T-03 | T | A technician edits a custody entry | Database trigger and linked hashes | `test_custody_rows_are_append_only`, `test_changed_entry_is_named` | SEC-03, SR-20 |
| T-04 | T | A technician removes the trigger and rebuilds the whole chain, but leaves the checkpoints | Signed checkpoints, with the key outside the database | `test_checkpoint_finds_rebuilt_chain` | SR-26, SEC-08 |
| T-05 | T | Someone changes the exported file and replaces its key | Signature, and a fingerprint sent separately | `test_replaced_key_is_found` | SR-28 |
| T-06 | R | A person denies having received an item | Only the receiver can accept, and the entry holds their name and time | `test_only_receiver_can_answer` | SR-17 |
| T-07 | I | A person outside the case tries case addresses one by one | Same 404 for "not yours" and "does not exist" | `test_outsider_gets_404` | SEC-02 |
| T-08 | I | A download link is forwarded | The link lasts 60 seconds | `test_link_expires_after_60_seconds` | SEC-07 |
| T-09 | D | Someone uploads very large files | Size limits, reading in pieces, members only | `test_file_size_limits` | SR-13 |
| T-10 | E | An investigator approves their own report | The service checks every version's author | `test_author_cannot_approve_own_report` | SEC-04 |
| T-11 | | Removed by CR-08 (program that read disk images) | | | |
| T-12 | | Removed by CR-08 (linked indicators) | | | |
| T-13 | | Removed by CR-08 (limits of the examination) | | | |
| T-14 | I | A member of one organization reaches another one's people, cases or evidence | People, cases and evidence are limited to the person's organization and cases | `test_no_organization_sees_another_ones_people_or_cases` | SEC-11 |
| T-15 | E | A team member accepts their own request or gives themselves a higher role | Only the owner answers requests and changes roles | `test_only_the_owner_answers_requests_and_changes_roles` | SR-45 |
| T-16 | R | A person denies that they logged in or gave a task | Audit log that no address changes | `test_login_and_logout_are_recorded`, `test_nobody_can_change_the_log` | SR-49, SEC-12 |
| T-17 | I | A person reads the audit log or another person's notices | The whole log is for administrators, and a member sees only entries of their own cases; notices are filtered by recipient | `test_only_an_administrator_reads_the_log`, `test_reading_marks_only_my_own_notices` | SR-49, SR-50 |
| T-18 | | Removed by CR-10 (list of all addresses) | | | |

**Risks we accept in version 1.0**

- A stranger can lock another person's login on purpose with three wrong tries. That person must wait 15 minutes.
- The administrator knows a new person's first password until that person changes it. The site cannot send email, so it cannot offer a link instead. Nothing forces the change.
- A forgotten password can be replaced only on the server, with `python manage.py changepassword <email>`.
- Someone who can write to the database can add a false entry with a correct hash after the last checkpoint. The next checkpoint then signs it. A checkpoint protects only the entries before it.
- Someone who can edit the database can also delete checkpoints, and then rebuild entries before the next checkpoint is signed. Only a copy kept somewhere else, such as an earlier export, would show it.
- Someone who controls the running server can use the signing key.
- The audit log is a normal table. It has no hash chain and no database trigger, so someone who can edit the database can change it. It is not evidence.
- Pillow has one known weakness without a repaired version. It needs a part that we never use. `changes/CR-02.md` explains it. No real case data is allowed before the team has checked the server settings on the real server.

## 4. Misuse cases

| No. | Misuse case | What happens |
|---|---|---|
| MC-01 | An investigator calls the approve address for their own report, without using the button | The server answers 403 and the report stays In review |
| MC-02 | A team member changes the case ID in the address to see another team's case | The server answers 404, as if the case did not exist |
| MC-03 | A holder who lost an item says the receiver has it | The holder stays responsible, because the receiver never accepted |
| MC-04 | A technician changes one letter in a custody entry before the export | The chain check names the entry, and the case cannot be closed |

## 5. Security requirements

SEC-01 to SEC-12 are listed in `01_SRS.md` section 2.3 and traced to stories, code and tests in section 8.

## 6. Design principles

| Principle | Example in our design |
|---|---|
| Least privilege | An administrator stays outside organizations, so cannot be added to a case |
| Separation of duties | The author of a report cannot approve it |
| Defence in depth | Four defences protect the custody chain (`02_DESIGN.md` section 5) |
| Deny by default | Every address needs login unless we say otherwise, and every role is refused unless listed |
| Fail safely | If saving an accepted handover fails, nothing changes and the old holder stays |
| Keep it simple | One function, `get_case_for`, checks access for every case address |
| Never trust input | The server calculates the hash itself and ignores one sent by the browser |

## 7. Weaknesses we guard against

| CWE | Weakness | Defence | Test |
|---|---|---|---|
| CWE-89 | SQL injection | Django queries with parameters; no SQL built from text | `test_search_treats_sql_as_text` |
| CWE-79 | Cross-site scripting | React escapes text; no raw HTML; files are sent as downloads | `shows note text as text, not HTML` (front end) |
| CWE-639 | Access by changing an ID | Membership is checked for every ID | `test_every_address_for_every_role` |
| CWE-434 | Dangerous file upload | Photos are checked by their first bytes; files are never run, and are stored outside the web folder | `test_photo_type_and_size_are_checked` |
| CWE-532 | Private data in logs | We log IDs and reference numbers only | `test_password_is_not_logged` |
| CWE-798 | Secrets in code | Secrets come from environment settings; Semgrep checks the code | Semgrep `p/secrets` in CI |

The safe demonstration in `docs/demos/` shows SQL injection in a small program that is not part of CaseTrace.
