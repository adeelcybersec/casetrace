# CaseTrace: design

## 1. Architecture

CaseTrace is one Django application with a React front end. It uses four layers, and each layer talks only to the one below it.

| Layer | Job | Where |
|---|---|---|
| Screens | Show data and collect input | `frontend/src/` |
| Views | Check permission, check input, call one service, return the result. Long lists use DRF `generics` views with `django-filter` (D-90) | `views.py`, `serializers.py`, `filters.py` |
| Services | Hold every rule of the system | `services.py` |
| Data | Tables, file storage | `models.py`, PostgreSQL, `evidence/storage.py` |

**Why one application?** A handover must change the holder and add a custody entry together or not at all. In one application with one database, one transaction does this. With separate services it would be much harder.

**In production** Django also serves the built React files with WhiteNoise, so there is one address and one Docker image. **In development** Vite serves the screens and forwards `/api`, `/_allauth` and `/accounts` to Django.

See `diagrams/01_context.md`, `10_component.md` and `11_deployment.md`.

## 2. Modules

| App | Owns these tables | Main functions |
|---|---|---|
| `accounts` | User | `add_user`, `update_user`, `give_name`, `set_email_notifications` |
| `organizations` | Organization, Membership, JoinRequest | `create_organization`, `request_to_join`, `accept_request`, `refuse_request`, `change_role`, `invite`, `answer_invitation` |
| `cases` | Case, CaseMember, Note | `open_case`, `add_member`, `move_case`, `reopen_case`, `add_note`; `overview` for the dashboard |
| `evidence` | Exhibit, DigitalFile, HashCheck | `register_exhibit`, `add_file`, `add_outside_file`, `check_hash`, `set_holder`, `record_outcome`, `hashes_match` |
| `custody` | CustodyEntry, Handover | `append_entry`, `verify_chain`, `send_handover`, `accept_handover`, `reject_handover`, `cancel_handover`, `send_reminders` |
| `tasks` | Task | `create_task`, `update_task`, `open_tasks_of` |
| `reports` | Report, Finding, Review | `start_version`, `save_draft`, `send_for_review`, `approve_report`, `return_report` |
| `export` | Checkpoint | `make_checkpoint`, `check_checkpoints`, `check_record`, `closing_checks`, `close_case`, `build_export` |
| `notifications` | Notification | `notify`, `notify_all`, `mark_read` |
| `audit` | AuditEntry | `record`, `entries` |
| `verifier` | none | `verify.py`, a separate program that does not import Django |

**Three rules between apps**

1. An app never writes to another app's tables. It calls that app's service. For example, `accept_handover` calls `evidence.services.set_holder`.
2. An app may read another app's tables.
3. Service files never import each other in a circle. This is why `custody` has two rule files. `custody/services.py` holds the chain and is used by everyone. `custody/handovers.py` holds the handover rules and uses `evidence`. For the same reason, `close_case` is in `export`, because closing must ask every other app first.

```text
reports.services  ->  export.checkpoints  ->  export.comparison  ->  evidence.services
export.services   ->  export.checkpoints  ->  custody.services
custody.handovers  ->  evidence.services  ->  custody.services
cases.services  ->  custody.services  ->  audit.services
tasks.services  ->  audit.services
organizations.services  ->  notifications.services
```

An arrow means "calls". These are the main paths. `diagrams/12_package.md` shows them all, including the helper files `export.signing` and `evidence.storage`. `audit.services`, `notifications.services` and the two helper files call no other app's service, so every path ends at one of them.

This is true for service files, not for whole apps. For example, `custody/handovers.py` uses `evidence`, and `evidence/services.py` uses the chain in `custody`. The apps depend on each other, but no service file does so in a circle.

## 3. How a request is checked

Every request passes these checks in this order. The first one that fails stops it.

| Step | Question | Answer if it fails |
|---|---|---|
| 1 | Is the person logged in, with an active account? | 401 |
| 2 | Does the person belong to this case? | 404 |
| 3 | Does the person's role allow this action? | 403 |
| 4 | Is the input correct? | 400 |
| 5 | Does the state allow it now? | 409 |

One kind of role is checked later: being the holder, sender, receiver or author. It can change from one moment to the next, so the service checks it after it has locked the case. A wrong person then gets 403, but only after the input was found correct.

Organizations are a second wall. A case belongs to one organization, only its people can be added, and `/people` shows only them. Lists such as cases and evidence are filtered to the person's own cases.

Steps 2 and 3 use one function, `get_case_for(user, case_id, roles)`, in `cases/permissions.py`. For an exhibit, file, handover or report, the view first finds its case and then calls the same function.

**Two people at the same moment.** Every service that changes a case first locks its case row with `select_for_update()`. The second person waits, then sees the new state and gets 409.

## 4. States

| Thing | States | Rules |
|---|---|---|
| Case | Draft → Open → In review → Approved → Closed | The first investigator moves Draft to Open. A returned report moves In review to Open. A case manager can reopen an Approved or Closed case with a reason. |
| Handover | Pending → Accepted, Rejected or Cancelled | Only one can be pending for each exhibit |
| Report version | Draft → In review → Approved or Returned | Approved and Returned are final |

What each case state allows:

| Action | Draft | Open | In review | Approved | Closed |
|---|---|---|---|---|---|
| Add people | Yes | Yes | Yes | Yes | No |
| Register evidence, add files, write notes | No | Yes | No | No | No |
| Give and update tasks | No | Yes | No | No | No |
| Write and send a report | No | Yes | No | No | No |
| Hand over, record an outcome, check a hash | No | Yes | Yes | Yes | No |
| Approve or return a report | No | No | Yes | No | No |
| Close | No | No | No | Yes | No |
| Reopen | No | No | No | Yes | Yes |

Approving a report and closing a case also need an unchanged custody record. If `check_record` finds a problem, the answer is 409.

After reopening, earlier outcomes stay. If an item physically comes back, it is registered as a new exhibit. The case needs a newly approved report version before it can close again.

A case has at most one unfinished report version, which is a Draft or In review. Only its author can edit or send it.

## 5. The custody chain

Each entry stores the hash of the entry before it. The hash of an entry covers all its fields, including that earlier hash. If one entry changes, its own hash no longer matches. If someone recalculates that hash, the next entry no longer matches.

| Action | When | Main details |
|---|---|---|
| `CASE_OPENED` | A case is created | number, title, authority, people and roles |
| `MEMBER_ADDED` | A person is added later | name, role |
| `EXHIBIT_REGISTERED` | An exhibit is registered | every field of the exhibit, first holder |
| `FILE_ADDED` | A photo, file or outside file is added | exhibit, file ID, file number, name, size, SHA-256, who calculated it |
| `HASH_CHECKED` | A file's hash is checked | file ID, SHA-256, whether it matches |
| `HANDOVER_ACCEPTED` | A receiver accepts | exhibit, from, to, purpose |
| `OUTCOME_RECORDED` | An outcome is recorded | exhibit, outcome, note |
| `REPORT_APPROVED` | A report is approved | version, SHA-256 of the PDF |
| `CASE_CLOSED` | A case is closed | number of exhibits |
| `CASE_REOPENED` | A case is reopened | reason |

- `FILE_EXAMINED` and `FILE_RECOVERED` were removed by CR-08. Old entries of these kinds stay, because the record is append-only, and the screen says that they cannot be read.
- Each custody entry is also written to the audit log. Tasks, notes and notices are not custody entries (D-81).
- `details` holds people's **names as they were at that moment**, next to their IDs. A lawyer can read the record, and a later name change does not alter it.
- Handovers that were sent, rejected or cancelled stay in the handover table. They are not custody entries, because the holder did not change.
- **Four defences:** only `append_entry` writes entries (Semgrep checks this); a database trigger refuses changes; the hashes show an edit; a signed checkpoint shows that the chain was rebuilt after it, as long as the checkpoint itself is still there.
- **Honest limit:** a checkpoint protects only the entries before it. Someone who can write to the database can add a false entry with a correct hash after the last checkpoint, and the next one then signs it. Someone who can edit the database can also delete checkpoints, and then rebuild entries before the next checkpoint is signed. They can also remove the closing entry together with its checkpoint, and then the case simply looks not closed. Only a copy kept somewhere else, such as an earlier export, would show it. Someone who also has the signing key can rebuild everything.

## 6. Export file

| File in the ZIP | Content |
|---|---|
| `package.json` | Format version, case number, export time, and the SHA-256 of every file below except the signature |
| `custody.json` | Every custody entry with all its fields and its hash |
| `evidence.json` | Exhibits, files, hashes and outcomes |
| `checkpoints.json` | Every checkpoint with its signature |
| `report.pdf` | The approved report |
| `public_key.pem` | The key that checks the signatures |
| `package.sig` | Ed25519 signature of the exact bytes of `package.json` |

A checkpoint signs these fields: format version, case, reason, entry count, last hash and time.

The **fingerprint** is the first 32 hexadecimal characters of the SHA-256 of the public key, in groups of four. The case manager sends it separately, for example by phone. Without it, an attacker could replace the key and sign a false file.

The checker works in this order:

1. Compare the key with the fingerprint, or warn that none was given.
2. Check the signature of `package.json`.
3. Check the hash of every file, and refuse missing or extra files.
4. Check the custody chain from entry 1.
5. Check that the last entry closes the case, and that only a reopening entry follows an earlier closing.
6. Check each checkpoint. Every `REPORT_APPROVED` and `CASE_CLOSED` entry must have one.
7. Compare `evidence.json` with the custody entries in both directions: every exhibit field, holder, outcome and file must match its entry, and nothing may be missing from either side.
8. Compare the case number with the entry that opened the case.
9. Compare the hash of `report.pdf` with the last `REPORT_APPROVED` entry.

If the signature is correct, it prints at the top the case number and the export time, because a real export of another case would pass every check. The reader must compare them.

It continues after a failure, so that it can still name the first entry that does not fit. If someone edits entry 3 and also recalculates its hash, that is entry 4, because entry 4 still holds the old hash of entry 3.

## 7. Screens

The screens follow the dark dashboard design chosen for CR-09 (D-79). It replaces the look of `reference/screens`.

| Screen | Address | What a person does there | API used |
|---|---|---|---|
| Login | `/login` | Log in by email or Google | allauth |
| Dashboard | `/` | See figures, charts, waiting work, my cases, tasks and recent activity | `GET /api/dashboard` |
| Cases | `/cases` | Search and filter cases, and open one | `GET /api/cases` |
| New case | `/cases/new` | Give title, authority, details and people | `POST /api/cases` |
| Case | `/cases/:id` | See state, next step, evidence, tasks, notes and custody timeline | `GET /api/cases/:id` and its parts |
| Register evidence | `/cases/:id/register` | Three steps: item, condition and seal, photo | `POST /api/cases/:id/exhibits` |
| Evidence items | `/evidence` | Search the items of all my cases | `GET /api/evidence` |
| Evidence | `/exhibits/:id` | See one item and its files, send it to someone | `GET /api/exhibits/:id` |
| Handover | `/handovers` | Accept or reject each item sent to me | `GET /api/handovers` |
| Write report | `/cases/:id/report` | Write a version and send it | `/api/reports/:id` |
| Review report | `/reports/:id/review` | Approve it or return it | `/api/reports/:id` |
| Close and export | `/cases/:id/close` | See what is missing, close, download | `GET /api/cases/:id/closing` |
| Organization | `/organization` | Join or make one; the owner manages members and invitations | `/api/organization`, `/api/organizations` |
| Notifications | `/notifications` | Read notices and mark them read | `/api/notifications` |
| Profile | `/profile` | Turn email notifications on or off | `PATCH /api/me/settings` |
| Users | `/users` | Manage accounts (administrator) | `/api/users` |
| Audit log | `/audit` | Read who did what (administrator) | `GET /api/audit` |
| Sign-up | `/signup` | Create an account | allauth |

A person who is not in an organization is sent to `/organization`.

**Names.** Sign-up asks only for an email and password. A person without a name is asked for one after the first login. Until then they cannot make or join an organization, open a case or be added to one, because custody entries keep names for ever.

The custody check on the Case page calls `check_record` in `export/checkpoints.py`, which runs `verify_chain`, `check_checkpoints` and `check_closing`, and then compares the case and evidence tables with the entries (`export/comparison.py`). Approving, closing and exporting call the same function, so all four give the same answer.

Login also needs three small pages that open from emailed links: `/verify-email/:key`, `/password/reset` and `/password/reset/:key`.

**Look:** IBM Plex Sans, and IBM Plex Mono for numbers and hashes. A dark page `#0b0f12`, a grouped sidebar and a top bar `#11171b`, blue `#5aa8f5` for the main colour, yellow `#F2B705` for evidence labels and focus, red `#ff8178` for refusing. The colours are in `frontend/src/index.css`.

## 8. Interface agreement

- All addresses start with `/api`. Data is JSON, except uploads, which are form data.
- Login uses a session cookie. Every change also needs the CSRF token.
- Dates are ISO 8601 in UTC.
- Login, sign-up and password addresses belong to allauth, under `/_allauth/browser/v1/`.

**Every error looks like this.** `fields` appears only for wrong input.

```json
{"message": "Give a reason for the rejection.", "reference": "7F3A21", "fields": {"reason": "This field is required."}}
```

| Code | Meaning |
|---|---|
| 400 | The input is wrong |
| 401 | Not logged in |
| 403 | Your role does not allow this |
| 404 | It does not exist, or you do not belong to its case or organization |
| 409 | Not possible in the present state, for example already answered |
| 500 | Something failed on our side. The person sees only a reference number |

The case, evidence, notification and audit lists come a page at a time: `{count, page, pages, next, previous, results}`. `?page=` picks the page and `?size=` its length, at most 50. A page that does not exist is 404.

While `DJANGO_DEBUG=1`, a logged-in administrator can read the interface at `/api/docs/` (D-83).

401 is possible on every address, and 404 on every address with an ID, so the tables do not repeat them. "Member" means any role in the case.

### People

| Address | Who | Input | Output | Errors |
|---|---|---|---|---|
| `GET /me` | Logged in | none | id, name, email, is_administrator, can_create_cases, organization, org_role, email_notifications | |
| `PATCH /me` | Logged in, name still empty | name | my account | 400, 409 name already set |
| `PATCH /me/settings` | Logged in | email_notifications | my account | 400 |
| `GET /dashboard` | Logged in | none | waiting work, open cases, figures for the charts, upcoming tasks, recent activity | |
| `GET /people` | Can open cases, or manages a case | search | active, named people of my organization: id, name | 400, 403 |
| `GET /users` | Administrator | none | list of accounts | 403 |
| `POST /users` | Administrator | name, email | the account; a set-password link is emailed | 400, 403 |
| `PATCH /users/:id` | Administrator | name, is_active | the account | 400, 403, 409 own account |

### Organizations

| Address | Who | Input | Output | Errors |
|---|---|---|---|---|
| `GET /organization` | Logged in | none | my organization and its members; or my requests and invitations | |
| `POST /organization` | Person with a name and no organization | name | the organization, me as owner | 400, 409 |
| `GET /organizations` | Logged in | none | names only | |
| `POST /organizations/:id/join` | Person with a name and no organization | message (optional) | the request | 400, 409 |
| `POST /join-requests/:id/accept` | Owner | role | the member | 400, 403, 409 |
| `POST /join-requests/:id/refuse` | Owner | none | nothing | 403, 409 |
| `POST /organization/invitations` | Owner | email, role | the invitation | 400, 403, 409 |
| `POST /invitations/:id/accept` | Invited person | none | the member | 409 |
| `POST /invitations/:id/decline` | Invited person | none | nothing | 409 |
| `PATCH /organization/members/:user` | Owner | role | the member | 400, 403, 409 |

### Cases

| Address | Who | Input | Output | Errors |
|---|---|---|---|---|
| `GET /cases` | Logged in | search, state, category, priority | one page of my cases | 400 |
| `POST /cases` | Owner or case manager of an organization | title, authority, investigators, analysts, description, category, priority | the case | 400, 403, 409 no name yet |
| `GET /cases/:id` | Member | none | case, people, my role | |
| `POST /cases/:id/members` | Case manager | user, role | the member | 400, 403, 409 |
| `POST /cases/:id/reopen` | Case manager | reason | the case | 400, 403, 409 |
| `GET /cases/:id/notes` | Member | none | notes | |
| `POST /cases/:id/notes` | Member | text, exhibit (optional) | the note | 400, 409 |
| `GET /cases/:id/custody` | Member | none | entries, each with its action and a one-line summary; unchanged, or the first wrong entry, checkpoint or item | |

### Tasks

| Address | Who | Input | Output | Errors |
|---|---|---|---|---|
| `GET /cases/:id/tasks` | Member | none | tasks | |
| `POST /cases/:id/tasks` | Case manager, Investigator | title, details, assignee, priority, deadline | the task | 400, 403, 409 |
| `POST /tasks/:id` | Assignee or case manager | status, method, tool | the task | 400, 403, 409 |

### Notifications and audit log

| Address | Who | Input | Output | Errors |
|---|---|---|---|---|
| `GET /notifications` | Logged in | unread | one page of my notices, and the unread count | |
| `POST /notifications/:id/read` | Logged in | none | nothing; only my own notice changes | |
| `POST /notifications/read` | Logged in | ids (none means all) | nothing | 400 |
| `GET /audit` | Administrator | none | the log, 50 a page | 403 |

### Evidence

| Address | Who | Input | Output | Errors |
|---|---|---|---|---|
| `GET /cases/:id/exhibits` | Member | none | exhibits | |
| `POST /cases/:id/exhibits` | Case manager, Investigator | item fields, photo | the exhibit | 400, 403, 409 |
| `GET /evidence` | Logged in | search, kind | one page of the items of my cases | 400 |
| `GET /exhibits/:id` | Member | none | exhibit, files, hash checks, pending handover | |
| `POST /exhibits/:id/files` | Member | file | the file with its SHA-256 | 400, 409 |
| `POST /exhibits/:id/outside-files` | Member | name, size, SHA-256, tool | the file | 400, 409 |
| `POST /files/:id/hash-checks` | Member | outside file only: SHA-256, reason | matches or not | 400, 409 |
| `GET /files/:id/link` | Member | none | link that lasts 60 seconds | 409 outside file |
| `GET /local-files/:token` | Member | none | the file; used only when R2 is not set up | |
| `POST /exhibits/:id/outcome` | Holder | outcome, note | the exhibit | 400, 403, 409 |

The examination, search, timeline, indicator, quick check, sample and demo addresses were removed by CR-08.

### Handovers

| Address | Who | Input | Output | Errors |
|---|---|---|---|---|
| `GET /handovers` | Logged in | none | pending handovers sent to me | |
| `POST /exhibits/:id/handovers` | Holder | receiver, purpose | the handover | 400, 403, 409 |
| `POST /handovers/:id/accept` | Receiver | none | the handover, custody entry number | 403, 409 |
| `POST /handovers/:id/reject` | Receiver | reason | the handover | 400, 403, 409 |
| `POST /handovers/:id/cancel` | Sender | none | the handover | 403, 409 |

### Reports, closing and export

| Address | Who | Input | Output | Errors |
|---|---|---|---|---|
| `GET /cases/:id/reports` | Member | none | versions and their states | |
| `POST /cases/:id/reports` | Investigator, Analyst | none | a new draft, filled from the last version | 403, 409 |
| `GET /reports/:id` | Member | none | report, findings, review, checks | |
| `PUT /reports/:id` | Author | summary, method, limits, findings | the draft | 400, 403, 409 |
| `POST /reports/:id/send` | Author | none | the report, In review | 400, 403, 409 |
| `POST /reports/:id/approve` | Case manager, not an author | none | the report, Approved | 403, 409 |
| `POST /reports/:id/return` | Case manager, not an author | comment | the report, Returned | 400, 403, 409 |
| `GET /reports/:id/pdf` | Member | none | link to the PDF that lasts 60 seconds | 409 not approved |
| `GET /cases/:id/closing` | Case manager | none | each closing condition, key fingerprint | 403 |
| `POST /cases/:id/close` | Case manager | none | the case | 403, 409 |
| `GET /cases/:id/export` | Case manager | none | ZIP file | 403, 409 not closed |

## 9. Database tables

See `diagrams/13_database.md`. Links between tables use `PROTECT`, so nothing that is still in use can be deleted. The one exception: deleting a user would delete that user's notices (`CASCADE`).

| Table | Important columns | Rules in the database |
|---|---|---|
| `accounts_user` | id (UUID), email, first_name, last_name, is_active, is_staff, email_notifications | email unique without regard to capital letters |
| `organizations_organization` | name, created_by, created_at | name unique |
| `organizations_membership` | user, organization, role, joined_at | one row for each user |
| `organizations_joinrequest` | kind, organization, user, role, message, state, created_at, decided_by, decided_at | one pending row for each organization and user |
| `cases_case` | id, number, organization, title, authority, state, description, category, priority, created_at | number unique |
| `cases_casemember` | case, user, role, added_by, added_at | one row for each case and user |
| `cases_note` | case, author, exhibit (optional), text, created_at | |
| `evidence_exhibit` | id (UUID), case, number, registered_by, created_at, kind, make_model, serial_number, received_from, condition, seal_number, storage_place, holder, held_since, outcome, outcome_note, outcome_at | case and number unique |
| `evidence_digitalfile` | id (UUID), case, number, registered_by, created_at, exhibit, kind, name, size, sha256, tool, storage_key | case and number unique |
| `evidence_hashcheck` | file, sha256, matches, reason, checked_by, checked_at | |
| `custody_custodyentry` | case, sequence, action, actor, occurred_at, details, prev_hash, entry_hash | case and sequence unique; no change or delete |
| `custody_handover` | exhibit, sender, receiver, purpose, state, reason, sent_at, answered_at, reminded_at | one pending row for each exhibit |
| `reports_report` | case, version, author, state, summary, method, limits, created_at, sent_at, pdf_key, pdf_sha256 | case and version unique |
| `reports_finding` | report, position, text, exhibit (optional) | report and position unique |
| `reports_review` | report, reviewer, decision, comment, decided_at | one review for each version |
| `export_checkpoint` | case, reason, entry_count, last_hash, made_at, signature | case and entry_count unique |
| `tasks_task` | case, title, details, assignee, priority, deadline, status, method, tool, created_by, created_at, done_at | |
| `audit_auditentry` | actor (optional), action, summary, case (optional), at | |
| `notifications_notification` | recipient, kind, text, link, created_at, read_at | |

- An **administrator** is a user with `is_staff`. Only the `createsuperuser` command makes one. It also saves a verified email address, or the administrator could not log in.
- `EvidenceItem` is an abstract model with the columns that `Exhibit` and `DigitalFile` share. It has no table.
- A `DigitalFile` is a photo (`PHOTO`), an uploaded file (`UPLOADED`) or an outside file (`OUTSIDE`). For an outside file, a person typed the hash and `storage_key` is empty.
- Numbers look like this: case `CT-2026-0001`, exhibit `E01`, file `E01-F1`, photo `E01-P1`.

## 10. File storage

`evidence/storage.py` has three functions, `save`, `open_file` and `make_link`, plus `remove` for a failed upload. One setting chooses R2 or the local folder. For R2, the boto3 options `request_checksum_calculation` and `response_checksum_validation` are set to `when_required`. An object name is `cases/<case id>/<file id>`, with no title and no person's name.

Saving a file:

1. Read the upload in pieces, calculate the SHA-256 and write it to storage.
2. Read it back from storage and calculate the SHA-256 again.
3. If the hashes match, lock the case, then save the row and the custody entry in one transaction.
4. If anything fails, remove the stored object.
