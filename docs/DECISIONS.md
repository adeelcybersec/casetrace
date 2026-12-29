# Decisions

Small choices made while following `BUILD_SPEC.md`, each with its reason.

## Confirmed by the team

These change or extend the specification. The team accepted them with `approved` at the end of stage 1.

| No. | Decision | Reason |
|---|---|---|
| D-01 | The login lock is "three wrong passwords within 15 minutes", not "three in a row". It ends 15 minutes after the first of the three. | The specified setting uses a counter in allauth, and its source (read in version 65.23.4) shows that a correct login does not reset the count. A test in stage 3 must still confirm this. |
| D-02 | A lead can reopen an Approved case as well as a Closed one, always with a reason. | Without this, a mistake found after approval could be corrected only by closing the case first. |
| D-03 | The holder records an exhibit's outcome. | The specification does not say who does. The holder is the person responsible for the item at that moment. |
| D-04 | We add small forms that the approved screens do not show: add a person, reopen, add a file or outside file, check a file, cancel a handover, record an outcome, give your name after the first login. The new case form accepts several investigators and reviewers, not one of each. We also add sign-up and three pages for emailed links. | The rules need them. They use the same style and are tested in the prototype. |

## Accounts and access

| No. | Decision | Reason |
|---|---|---|
| D-05 | Only the `createsuperuser` command makes an administrator. | No screen can then be misused to gain that power. |
| D-06 | An administrator cannot disable their own account. | The system could otherwise be left without an administrator. |
| D-07 | A request without login gets 401. | The screens can then tell "log in again" from "not allowed", which is 403. |
| D-08 | A person has one role in each case. | One role is easy to check and keeps the author and reviewer apart. |
| D-09 | A person who wrote any version of a case's report cannot approve or return a report in that case. | A new version starts as a copy, so it may still hold their words. |
| D-10 | People cannot be removed from a case in 1.0. | The specification lists only adding people, and old records still name them. |
| D-11 | An item held by a disabled person cannot be moved, and their unfinished report cannot be sent, until the account is enabled again. No other report version can be started meanwhile, so the case waits. | This is a known limit. A special takeover rule would weaken the two-person rule, so it is in the 1.1 backlog. |
| D-12 | People who can open cases or lead one can search active people by name and email. | They must choose the right person, and two people may share a name. |
| D-34 | A lead can add another lead. | If the only lead is disabled, the whole case freezes. A second lead prevents this, but only if added before that happens. |
| D-35 | A person gives a name once, after the first login. An administrator can correct it. | The specified sign-up fields have no name, and a custody entry with an empty name could never be corrected. |

## Data

| No. | Decision | Reason |
|---|---|---|
| D-13 | The number in CT-2026-0001 comes from the row ID. | The database never gives one ID twice, so two people cannot get the same number. Numbers may skip and do not start again each year. |
| D-14 | Users, exhibits and files have UUIDs. Other tables have plain integers. | The given user model uses a UUID, and a file needs its ID before it is saved, to name the stored object. Access never depends on an ID being hard to guess. |
| D-15 | `EvidenceItem` is an abstract model without a table. | It shows generalization while each real table stays simple to read. |
| D-16 | A `HashCheck` table keeps every later hash check. | The approved evidence screen shows more than one hash for a file, with who recorded it. |
| D-17 | A photo of the item is required when an exhibit is registered. | The approved screen makes it one of the three steps. |
| D-18 | A returned report version is final, and corrections make a new version. | The approved screen shows version 2 being written after version 1 was returned. |
| D-19 | Outcomes stay after a case is reopened. An item that comes back is registered as a new exhibit. | The earlier outcome was true at that time and must stay on record. |

## Custody and export

| No. | Decision | Reason |
|---|---|---|
| D-20 | The custody chain itself is built in stage 3, and handovers stay in stage 5. | Opening a case already writes entry 1. |
| D-21 | Handover rules are in `custody/handovers.py`, and the chain is in `custody/services.py`. | Evidence uses the chain, and handovers use evidence. One file would make a circular import. |
| D-22 | `close_case` is in `export/services.py`. | Closing must ask every other app first, and export is the only app that may call them all. |
| D-23 | `Case` belongs to `cases` but can also be imported from `custody.models`. | The given code and test import it from there. |
| D-24 | Rejected and cancelled handovers are not custody entries. | The holder did not change, and the approved screen numbers the entries this way. They stay in the handover table. |
| D-25 | Custody entries keep people's names as they were at that moment. | A lawyer can read them, and a later name change does not alter the record. |
| D-26 | People chosen when a case is opened are listed in entry 1, and the new case form accepts several. Only people added later get their own entry. | The approved screens number the handover as entry 4. The story needs two investigators, but the approved form shows one list, so the prototype lets it take more than one. |
| D-27 | The PDF is made once, at approval, and its hash goes into the custody entry. | The approved document can then be checked against the chain. |
| D-28 | The fingerprint is 32 hexadecimal characters. | This matches the approved export screen, and it is short enough to read aloud on the phone. |
| D-29 | No custody entry is added to a closed case, except the one that reopens it. | The closing checkpoint then covers the whole record. |

## Project

| No. | Decision | Reason |
|---|---|---|
| D-30 | The empty `master` branch was renamed `main` before the first commit. | The given CI and CD files watch `main`. |
| D-31 | The safe demonstration of vulnerable code is made in stage 3. | It is code, and stage 1 allows none. |
| D-32 | Signing and checkpoints (US-24) are built in stage 6, before report review. | Approving a report already signs a checkpoint. |
| D-33 | Stage 8 files are `LEGACY_SYSTEM.md` and `changes/CR-01.md` to `CR-03.md`. | The specification asks for them but gives no names. |

## Prototype

| No. | Decision | Reason |
|---|---|---|
| D-36 | The menu shows a person's name but not a case role. The case screen shows "Your role". | A role belongs to one case, so one role in the menu, as on the approved screens, could be wrong. |
| D-37 | Sample data is kept in the browser tab, behind functions in `frontend/src/api`. | Later stages replace the inside of these functions, and the screens stay the same. |
| D-38 | `?view=loading`, `?view=empty` and `?view=error` show the special views of a screen. | We can then show and test them at any time. They go away with the sample data. |
| D-39 | The fonts are installed as packages, not loaded from Google. | The screens then work offline, and no other company learns who opens them. |
| D-40 | TypeScript 6 is used, not 7. | The lint tool does not support version 7 yet. |
| D-41 | A new report version begins with a button that says so. | Opening a page should never create a version by accident. |

## Building stages 3 to 8

| No. | Decision | Reason |
|---|---|---|
| D-42 | An account made by an administrator starts with a verified email. | The person sets the password through a link sent to that email, which proves the same thing. |
| D-43 | All screens were connected to the server in one step, after the back end was ready. | The screens already used one set of functions in `src/api`, so only the inside of those functions changed. |
| D-44 | A finding links to one exhibit or none, not to several. | The form has one list, and one foreign key is simpler than an extra table. |
| D-45 | A repeated hash check does not store a tool. | For a stored file the tool is always CaseTrace. For an outside file, the first record already names it. |
| D-46 | `check_record` checks the chain and the checkpoints together. | The case page, approval, closing and export then cannot give different answers. |
| D-47 | There is one `.env` file and one list of addresses, `config/urls.py`. | A reader finds each thing in one place. |
| D-48 | The PDF shows Latin letters only. | Urdu needs another font and right-to-left layout. This is a known limit. |
| D-49 | Download links without R2 also need login. | A forwarded link then opens nothing for a stranger. |
| D-50 | A case with a changed record cannot be closed. | Closing signs the record, and we must not sign a wrong one. |
| D-51 | If a stored file does not match its hash, the server answers 500 and saves nothing. | The person did nothing wrong, and a retry may work. |
| D-52 | Settings use `127.0.0.1` for the database, not `localhost`. | On Windows, `localhost` tried IPv6 first and each connection took two seconds longer. |
| D-53 | Database connections stay open for a minute in production, but not in development. | Opening one is slow. The development server makes a new thread for each visitor, and in our speed test it used up every connection. |
| D-54 | `seed_demo` works only when `DJANGO_DEBUG` is on, and it prints a new random password. | Nobody can add known accounts to a real server by mistake. |
| D-55 | CI ignores one named Pillow weakness and blocks all others. | No repaired version exists, and we do not use the weak part. See `changes/CR-02.md`. |
| D-56 | The reminder command is started from outside, for example by cron. | A job system would be another package to install and explain. |
| D-57 | The full check also compares the evidence tables with the entries. | A technician could change only a table, and the server would then sign wrong details in the PDF or export. |
| D-58 | The addresses of allauth for a logged-in account are closed. | We do not use them, and one could set a password without an emailed link. |
| D-59 | The Windows installer carries the Docker images and needs Docker Desktop. | It runs the same image that we tested, and adds no package. |
| D-60 | Examination uses The Sleuth Kit and YARA, and does not read disks with our own code. | Laboratories know these tools, and reading a file system correctly is hard. |
| D-61 | The examiner is a separate program without our settings. | It reads files of suspects, so a fault in it must not reach the server. |
| D-62 | The custody entry holds a summary and the hash of the result, not the whole result. | A result can have thousands of lines, and the hash is enough to see a change. |
| D-63 | Hayabusa runs as an unchanged, separate program, and only in the Docker image. | It is a Linux program with its own licence. A fixed SHA-256 makes sure that we always get the same file. |
| D-64 | A Hayabusa alert replaces our alert only when both have the same technique number. | The shared rules are better known than our own, but nothing may disappear without a replacement. |
| D-65 | The timeline and the indicators are calculated when the page opens, and are not saved. | They always fit the newest results, and no new table is needed. |
| D-66 | A search adds no custody entry. | It changes nothing, and it does not save a result. |
| D-67 | An error in one file inside an image is caught with `except Exception`. | A made-up file can cause any error in the libraries, and it must not stop the examination of the others. This is not a bare `except`, and the page shows the file as unreadable. |
| D-68 | At most two examinations or searches run at the same time. PostgreSQL holds the two places. | The server has two processes, so a counter in memory would not be shared. If a process stops, PostgreSQL gives the place back. |
| D-69 | The demo cases use the sample files of the tests. | One copy is enough, and the tests prove that these files give findings. |
| D-70 | The first screen is "Check a file", and the dashboard is at `/tasks`. | A new person sees at once what the program does. Waiting tasks are named on the first screen, so nobody misses them. |
| D-71 | A quick check saves nothing on the server. The browser keeps the file until the person saves it. | No unowned files stay on the server, and no new table or cleaning job is needed. |
| D-72 | If a file is saved but its examination fails, the page says so and does not offer to save it again. | Evidence cannot be deleted, so a second click must not add it twice. |
| D-73 | The "Continue with Google" button is hidden by `GOOGLE_LOGIN_ENABLED = false` in `LoginPage.tsx`. The server side of Google login stays. | No Google client is set up yet, so the button could only fail. Setting the value to `true` brings it back. |
| D-74 | Old custody entries `FILE_EXAMINED` and `FILE_RECOVERED` stay in the database after CR-08, and the page shows them as "cannot be read". | The record is append-only, so removing a feature must not change or delete its past entries. |
| D-75 | The case manager does not write reports, and investigators and analysts do. | The manager reviews, and a person never approves a report they wrote. If the manager could write, a case with one manager could get stuck. |
| D-76 | An analyst may add files, record hashes and write notes, but may not register a new item. | Analysts work on items that others bring in. Their files and notes still enter the same custody record. |
| D-77 | Migration `cases/0003` renames LEAD to MANAGER and REVIEWER to ANALYST. Custody entries keep the old names. | The record is append-only. The old names in old entries show what was true then. |
| D-78 | The charts are plain SVG in `components/Charts.tsx`, not a chart package. | Two simple charts need about 100 lines. A student can explain every line, and there is no package to keep up to date. |
| D-79 | The screens follow the dark dashboard design that the project owner chose on 2026-12-29, not `reference/screens`. Name, logo and colours are our own. | The owner asked for this look. Copying another product's name or brand would mislead. |
| D-80 | The invented data is written by hand in `many_cases.py` with a fixed random seed, not with Faker. | No new package is needed, and the same data comes out on every computer. |
| D-81 | Tasks and the audit log are outside the custody record. | Custody is about evidence and must never change. Tasks change often, and the log also holds logins, which are not about one case. |
| D-82 | `EMAIL_VERIFICATION=off` in `.env` skips the email link, only while `DJANGO_DEBUG=1`. Tests always use the real rule. | The team asked for quick sign-ups while developing. A real server must still prove that each person owns their email. |
| D-83 | A Swagger page at `/api/docs/` (drf-spectacular, with its files served by this server). It exists only while `DJANGO_DEBUG=1`, and only a logged-in administrator can open it. `config/api_docs.py` adds each address's input from outside, so the views stay plain functions. | The team asked to see the API. End users and outsiders must not get a map of every address. |
| D-84 | Organizations keep teams apart. A person belongs to one organization only (one-to-one `Membership`). Every case belongs to the organization of the person who opened it, and only that organization's people can be added to it or seen in `/people`. | The project owner asked for tenants that can never see each other. One organization per person makes mixing impossible by the database itself. |
| D-85 | Organization roles: Owner (made with the organization, one only), Case manager (may open cases) and Team member. Case roles (manager, investigator, analyst) stay per case. `User.can_create_cases` became a property read from the role. | The owner gives the right to open cases. A case still needs its own roles, because one person can investigate one case and analyse another. |
| D-86 | A new person joins by asking an organization (the owner accepts with a role, or refuses) or by an invitation from the owner (the person accepts or declines). Accepting one cancels the person's other waiting requests. The list of organizations shows names only. | Both ways the project owner asked for. Names only, so a stranger learns nothing about members or cases. |
| D-87 | Data made before organizations went into "First organization": the first person who could open cases became its owner, the others case managers or team members. Site administrators stay outside every organization. | Nothing is lost, and the site's operators are not part of any team. |
| D-88 | Notices are rows in `notifications.Notification`, made only by `notifications.services.notify`. They also go by email after the change is saved, unless the person turned "Email notifications" off in the profile. The bell shows the newest 5, the notifications page all of them. Toasts show new ones; more than five stack. | One place for every notice. The email never holds case details, and a failed email never loses the notice. |
| D-89 | Members' emails are sent only to the owner of their organization. Everyone else sees names. | The project owner asked for it; it also limits what a member can collect about others. |
| D-90 | The long lists (cases, evidence, notifications, audit log) are DRF `generics` list views with `config.pagination.StandardPagination`, `django-filter` `FilterSet` classes and `ModelSerializer` rows. Changes still go through the service files. A page that does not exist is 404, as DRF answers it. | The project owner asked for the usual DRF way. Services keep the locking and custody rules in one place. |
| D-91 | The logo the project owner chose is in `frontend/public` (full on the login screen, the emblem in the sidebar and as the tab icon). | It is the team's own picture. Its text says "CaseTracer"; the app name stays CaseTrace until the team decides. |
| D-92 | Email: spaces are taken out of the app password, port 465 uses SSL and others TLS, a send waits at most 15 seconds, and the sender defaults to `EMAIL_HOST_USER`. A failed account email is logged by kind only, and the sign-up still succeeds. | Gmail shows app passwords with spaces. An SMTP error can contain the address, which must not be logged. |
| D-93 | `seed_organizations` adds two invented organizations with every role and at least one row in every table. Outside development it runs only with `ALLOW_DEMO_DATA=1`, and it prints a new random password. Tables that only Django and allauth use get harmless invented rows. | The project owner asked for a full database on the hosted copy. A real server still refuses invented people, as D-54 wants. |
| D-94 | The hosted copy runs on Railway, with files on its disk (`STORAGE_BACKEND=local`). Tests stay on GitHub, and Railway starts a version only after they pass. `scripts/start.sh` prepares the database and gives up root's rights before the web server starts. | The owner's own server is for commercial use only. Railway runs our Dockerfile and has PostgreSQL and a disk. Runners are free for a public repository. |
| D-95 | Below 1024 px the menu closes behind a Menu button. A table whose box is narrower than 672 px (768 px for the evidence list) shows each row as a card, with Tailwind container queries and written table roles. | On a phone the open menu filled the screen and tables hid their last columns. One rule in `Table.tsx` serves every page, and the roles keep the table readable for screen readers. |
| D-96 | The demonstration data reads like real casework: `demo_stories.py` holds the words and `demo_pictures.py` draws the photos. The screens no longer say "invented", but these documents do. Every person, laboratory and case is made up, and every email ends in `example.com`. | The project owner asked for data that looks original in a demonstration. Device and tool names are ordinary product names and say nothing about their makers. |
| D-97 | CaseTrace sends no email. An administrator makes each account with a first password, and the person changes it in the profile. Only three allauth addresses are open: login, session and password change. This replaces D-73 and D-92. | The hosted site cannot send email, so sign-up and password reset never worked there. The profile form is new: without it the administrator would know everyone's password for ever, and custody entries must show who really acted. |
| D-98 | Google login, Cloudflare R2, the Windows installer and Swagger were removed (CR-10). The migration drops the three Google tables by hand. | Nothing used them. Django does not drop the tables of a removed package, and they would have stopped `manage.py flush`. |
