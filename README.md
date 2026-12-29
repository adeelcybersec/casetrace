# CaseTrace

CaseTrace records forensic cases, evidence, custody and reports. It keeps the custody record tamper-evident and exports a signed file that an outsider can check on their own computer.

Each organization sees only its own cases. It also has case roles, investigation tasks, notifications, an audit log and a dashboard.

It is a course project in software engineering.

> **Use invented case data only.** No real case data was ever allowed before the upgrade to Django 5.2 (`docs/changes/CR-02.md`). It is still not allowed until the team has checked Google login, file storage and the server settings with real accounts.

## Start it

`docs/INSTALLATION.md` explains every step. The short version, for Windows:

```bash
copy .env.example .env            # then replace each "change-me"
docker compose up -d              # PostgreSQL
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createcachetable
python manage.py make_signing_key
python manage.py seed_demo        # invented data; prints the password
python manage.py runserver
```

In a second window:

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173.

## Check it

| Folder | Command | Checks |
|---|---|---|
| `backend` | `pytest` | All server tests |
| `backend` | `black --check -l 100 .` and `flake8 .` | Style |
| `frontend` | `npm test -- --run`, `npm run lint`, `npm run typecheck` | Screens |
| `verifier` | `python verify.py case.zip --fingerprint <fingerprint>` | One exported file |

## Where to read

| Question | File |
|---|---|
| How do I use it? | `docs/USER_MANUAL.md`, and `docs/HOW_TO_USE.md` for a demonstration |
| How is it installed or hosted? | `docs/INSTALLATION.md`, `docs/DEPLOY_RAILWAY.md` |
| What must it do? | `docs/01_SRS.md` |
| How is it built? | `docs/02_DESIGN.md` |
| How is it protected? | `docs/05_SECURITY.md` |
| What was tested? | `docs/06_TEST_REPORT.md` |
| What changed? | `docs/RELEASE_NOTES.md` |
| Where is each course topic? | `docs/COURSE_MAP.md` |
| What did the AI do? | `docs/AI_USE.md` |
