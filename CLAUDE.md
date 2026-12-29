# CaseTrace: working rules

CaseTrace records forensic cases, evidence, custody and reports, and exports a signed file that an outsider can check. It is a Software Engineering course project. The students must defend it in a viva, so their understanding matters as much as working code.

**After any interruption:** read `docs/BUILD_SPEC.md` and `docs/PROGRESS.md`, then continue from the first unticked box. `docs/BUILD_SPEC.md` is the source of truth. `docs/DECISIONS.md` records the small choices.

## Stages

- Work through the stages in section 11 of the build specification, in order.
- Stage 1 is design only. Write no application code until the team replies `approved`.
- At the end of each stage, stop and show:
  - what was made, in at most 10 lines
  - which files to read, in order
  - which course topics the stage demonstrates
  - three viva questions with short answers
  - one small task for the team
- `next` means start the next stage. `continue to the end` means do the remaining stages without stopping. The stop after stage 1 always stays.
- Commit after each story, on a branch, with a clear message. Do not push, deploy or create cloud resources.
- Choose small details yourself and note them in `docs/DECISIONS.md`. Ask only when the answer changes the design.
- Follow the dark dashboard design chosen on 2026-12-29 (`docs/DECISIONS.md` D-79). Use CaseTrace's own name and colours, never another product's.

## Simplicity

- Build only what the build specification lists. No extra features, layers, patterns or packages.
- Use standard Django and DRF: `generics` list views with the page class in `config/pagination.py`, `django-filter` `FilterSet` classes and `ModelSerializer` output (D-90). Most functions should fit in about 30 lines.
- Add a comment only to explain why, not what.
- If a student could not explain the code after one reading, simplify it.

## Honesty

- Never invent interviews, user tests, sign-offs, measurements, meeting notes or test results. Make the form and mark it `TO BE FILLED BY THE TEAM`.
- Say a check passed only after running it and seeing it pass.
- Keep `docs/AI_USE.md` up to date.
- Use invented case data only.
- Say "tamper-evident". Never say "tamper-proof", "court-admissible" or "ISO compliant".

## Architecture

- Each app's service files hold its rules. Views only check permission, check input, call one service and return the result.
- An app never writes to another app's tables. It calls that app's service.
- Every service that changes a case first locks the case row with `select_for_update()`.
- Only `append_entry` in `custody/services.py` creates custody entries.
- Service files never import each other in a circle. See `docs/diagrams/12_package.md`.
- An outsider gets 404. A member with the wrong role gets 403. A wrong state gives 409.
- Write only code that runs on both Django 5.1 and 5.2.

## Secure coding

- Check every input on the server.
- Use exceptions for user mistakes, and assertions only in tests. Never use a bare `except`.
- Show users a plain message and a reference number, never a stack trace.
- Never log passwords, session keys, evidence content or report text.

## A story is finished only when

- its tests pass, and black, flake8, Bandit and the migration checks are clean
- the screen works in the browser
- the traceability table, diagrams and course map still match the code
- it is explained in one short paragraph the team can say aloud

## Commands

All of these commands work.

| Since | Folder | Command | Use |
|---|---|---|---|
| Stage 2 | `frontend` | `npm ci` | Install packages |
| Stage 2 | `frontend` | `npm run dev` | Start the screens |
| Stage 2 | `frontend` | `npm run lint`, `npm run typecheck`, `npm test -- --run`, `npm run build` | Check the front end |
| Stage 3 | root | `docker compose up -d` | Start PostgreSQL |
| Stage 3 | `backend` | `pip install -r requirements.txt` | Install packages |
| Stage 3 | `backend` | `python manage.py migrate`, `python manage.py createcachetable` | Prepare the database |
| Stage 3 | `backend` | `python manage.py createsuperuser` | Make an administrator |
| Stage 3 | `backend` | `python manage.py runserver` | Start the server |
| Stage 3 | `backend` | `pytest` | Run the tests |
| Stage 3 | `backend` | `black --check -l 100 .`, `flake8 .` | Check style |
| Stage 3 | `backend` | `python scripts/check_migration_conflicts.py`, `python manage.py makemigrations --check --dry-run` | Check migrations |
| Stage 3 | root | `bandit -ll -r backend -x backend/tests` | Check security |
| Stage 7 | `backend` | `python manage.py seed_demo` | Add invented data |
| CR-09 | `backend` | `python manage.py seed_demo --many` | Add 29 more invented cases over a year, for the charts |
| CR-09 | `backend` | `python manage.py seed_demo --many --for <email>` | The same, with that person in the cases, so their own dashboard is full |
| CR-09 | `backend` | `python manage.py seed_organizations` | Add two invented organizations with every role, and a row in every table |
| CR-09 | browser | http://localhost:8000/api/docs/ | The Swagger page, for a logged-in administrator while developing |
| Stage 7 | `verifier` | `python verify.py case.zip --fingerprint <key fingerprint>` | Check an exported file |
