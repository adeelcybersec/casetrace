# CaseTrace: security

Every defence below is built, and every test named here exists and passes.

## 1. What we protect

| Asset | Why it matters |
|---|---|
| Custody chain | If it can be changed quietly, the product has no purpose |
| Evidence files and reports | They are private and may name people |
| Accounts | A stolen account can act in another person's name |
| Signing key | Whoever has it can sign a false record |

## 2. Who might attack

- **A stranger** on the internet, without an account.
- **A team member** outside the case, or inside it with the wrong role.
- **A person with access to the database**, such as a technician.
- **Someone who receives the exported file** and changes it before passing it on.

## 3. Threats (STRIDE)

S is spoofing, T is tampering, R is repudiation, I is information disclosure, D is denial of service, and E is elevation of privilege.

| No. | Type | Threat | Defence | Test | Req. |
|---|---|---|---|---|---|
| T-01 | S | A stranger guesses a password | Lock after three wrong passwords; Argon2 | `test_three_wrong_passwords_lock_the_account` | SR-04, SEC-10 |
| T-02 | S | A stranger signs up with a victim's email first, then waits for the victim to use Google | Remove the unverified password when Google is linked | `test_google_wipes_password_set_before_email_was_verified` | SR-02 |
| T-03 | T | A technician edits a custody entry | Database trigger and linked hashes | `test_custody_rows_are_append_only`, `test_changed_entry_is_named` | SEC-03, SR-20 |
| T-04 | T | A technician removes the trigger and rebuilds the whole chain, but leaves the checkpoints | Signed checkpoints, with the key outside the database | `test_checkpoint_finds_rebuilt_chain` | SR-26, SEC-08 |
| T-05 | T | Someone changes the exported file and replaces its key | Signature, and a fingerprint sent separately | `test_replaced_key_is_found` | SR-28 |
| T-06 | R | A person denies having received an item | Only the receiver can accept, and the entry holds their name and time | `test_only_receiver_can_answer` | SR-17 |
| T-07 | I | A person outside the case tries case addresses one by one | Same 404 for "not yours" and "does not exist" | `test_outsider_gets_404` | SEC-02 |
| T-08 | I | A download link is forwarded | The link lasts 60 seconds | `test_link_expires_after_60_seconds` | SEC-07 |
| T-09 | D | Someone uploads very large files | Size limits, reading in pieces, members only | `test_file_size_limits` | SR-13 |
| T-10 | E | An investigator approves their own report | The service checks every version's author | `test_author_cannot_approve_own_report` | SEC-04 |
| T-11 | E | A suspect builds a disk image that attacks the program that reads it | The examiner runs as a separate program without our secrets, on a copy, with a time limit | `test_examiner_gets_no_secret`, `test_slow_examination_is_stopped`, `test_damaged_image_does_not_break_the_server` | SR-32 |
| T-12 | I | A person learns from the linked indicators that a case of others has the same address | Only cases of which the person is a member are compared | `test_indicator_links_only_cases_of_this_person` | SR-37, SEC-02 |
| T-13 | D | A suspect's file uses all time or memory, or hides other files from the examination | Limits for time, memory, events and parallel examinations; an error stays with its own file | `test_endless_query_is_stopped`, `test_only_two_examinations_run_at_the_same_time`, `test_any_error_in_one_file_does_not_stop_the_others` | SR-32 |

**Risks we accept in version 1.0**

- A stranger can lock another person's password login on purpose with three wrong tries. That person can still use Google or reset the password.
- Someone who can write to the database can add a false entry with a correct hash after the last checkpoint. The next checkpoint then signs it. A checkpoint protects only the entries before it.
- Someone who can edit the database can also delete checkpoints, and then rebuild entries before the next checkpoint is signed. Only a copy kept somewhere else, such as an earlier export, would show it.
- Someone who controls the running server can use the signing key.
- The separate examiner is not a full sandbox. It runs as the same system user as the server, so a successful attack on it could still read files of that user, also the signing key.
- Pillow has one known weakness without a repaired version. It needs a part that we never use. `changes/CR-02.md` explains it. No real case data is allowed before the team has checked Google login, R2 and the server settings with real accounts.

## 4. Misuse cases

| No. | Misuse case | What happens |
|---|---|---|
| MC-01 | An investigator calls the approve address for their own report, without using the button | The server answers 403 and the report stays In review |
| MC-02 | A team member changes the case ID in the address to see another team's case | The server answers 404, as if the case did not exist |
| MC-03 | A holder who lost an item says the receiver has it | The holder stays responsible, because the receiver never accepted |
| MC-04 | A technician changes one letter in a custody entry before the export | The chain check names the entry, and the case cannot be closed |

## 5. Security requirements

SEC-01 to SEC-10 are listed in `01_SRS.md` section 2.3 and traced to stories, code and tests in section 8.

## 6. Design principles

| Principle | Example in our design |
|---|---|
| Least privilege | An administrator cannot see a case unless added to it |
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
