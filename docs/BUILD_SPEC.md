# CaseTrace: guided build for our Software Engineering course

> **Changed by CR-10 on 2026-12-30:** sign-up, emailed links, every other email, Google login, Cloudflare R2, the Windows installer and the Swagger page were removed. The parts below that describe them are kept as history. See `docs/changes/CR-10.md`.

You are our senior engineer and teacher. We are BS Cyber Security and Digital Forensics students. We must **defend this project in a viva**, so our understanding matters as much as working code. Keep everything simple enough to explain after reading it once.

We also want to reuse what we learn, and some of the material, in later software engineering and secure software engineering projects.

## 1. How we work together

1. Read this whole file. Save it as `docs/BUILD_SPEC.md`.
2. Work through the stages in section 11, in order. **Stage 1 is design only. Do not write application code until we reply `approved`.**
3. At the end of each stage, stop and show us:
   - what was made, in at most 10 lines
   - which files to read, in order
   - which course topics this stage demonstrates
   - three viva questions with short answers
   - one small task for us to do ourselves
4. We reply `next` to continue, or ask for changes. If we reply `continue to the end`, do the remaining stages without stopping. The stop after stage 1 always stays.
5. Create `CLAUDE.md` with these rules and the main commands, under 100 lines. Keep `docs/PROGRESS.md` with a checkbox for every story. After any interruption, read both and continue from the first unticked box.
6. Choose small details yourself, and note them in `docs/DECISIONS.md` with one line of reasoning. Ask only when the answer changes the design.
7. Commit after each story on a branch, with a clear message. Do not push, deploy or create cloud resources.
8. If a `reference/screens` folder exists, it holds our approved screens as HTML. Follow their layout, words and colours. Do not copy their file format.

### Simplicity rules

- Build only what this file lists. No extra features, layers, patterns or packages.
- Prefer plain functions and standard Django over clever code. Most functions should fit in about 30 lines.
- Add a comment only to explain why, not what.
- If one of us could not explain a piece of code after one reading, simplify it.

### Honesty rules

- Never invent interviews, user tests, customer sign-offs, sprint measurements, meeting notes or test results. Make the form, mark it `TO BE FILLED BY THE TEAM`, and tell us what to do.
- Say a check passed only if you ran it and saw it pass.
- Keep `docs/AI_USE.md`, a plain record of what you produced and what we changed. We will follow our professor's rules on AI use.
- Use invented case data only.

## 2. The product

CaseTrace is a small web application where a forensics team records cases, evidence, who holds each item, and reports. When a case closes, it exports a signed file that an outsider can check on their own computer.

**The story it must support:** Sana opens a case for a stolen phone. Ali registers the phone with a photo and hands it to Bilal, who accepts. Bilal records findings and writes a report. Hina returns it once, then approves it. Sana closes the case. A lawyer checks the signed file. If anyone changed one letter, the checker says which entry is wrong.

### Six features in version 1.0

1. Accounts and four roles
2. Cases with clear states
3. Evidence with photos and SHA-256 hashes
4. Two-person handover with a custody record
5. Reports that a second person reviews
6. Signed export and an offline checker

**Not in 1.0:** plots, custom settings, importing from other tools, QR codes, AI, several organisations, disk or phone imaging. Put plots, settings and imports in the backlog for release 1.1.

**Wording:** say "tamper-evident". Never say "tamper-proof", "court-admissible" or "ISO compliant".

## 3. Technology

| Part | Use |
|---|---|
| Back end | Python 3.12, Django 5.1, Django REST Framework 3.17 |
| Database | PostgreSQL 16, also in development and tests |
| Login | django-allauth: email and password, or Google. No username |
| Files | Cloudflare R2 through boto3; a local folder when R2 is not set up |
| Front end | React, TypeScript, Vite, Tailwind CSS, React Router |
| PDF and signing | ReportLab, and Ed25519 from `cryptography` |
| Checks | black, flake8, Bandit, Semgrep, pytest, Vitest, GitHub Actions |

It is one Django application. In production Django serves the built React files with WhiteNoise, so there is one address and one Docker image. In development, Vite forwards `/api`, `/_allauth` and `/accounts` to Django. `docker-compose.yml` starts only PostgreSQL.

Django 5.1 stopped receiving security fixes in December 2025. We keep it for version 1.0 because it is our chosen version, and upgrade to 5.2 in stage 8 as our real **platform adaptation** example. Write only code that also runs on 5.2. The README must say: no real case data before that upgrade.

### Folders

```text
backend/
  config/     settings and addresses
  accounts/   users and login
  cases/      cases, members, notes
  evidence/   exhibits, files, hashes, storage
  custody/    custody entries and handovers
  reports/    reports, reviews, PDF
  export/     signing and the export file
  tests/   scripts/
frontend/src/   pages, components, api, types
verifier/       separate checker, does not import Django
docs/   templates/
```

Each app has a `services.py` holding its rules. Views only check permission, check input, call a service and return the result. An app never writes to another app's tables.

## 4. Rules of the system

### Accounts

- Email is the only login name, saved in lower case. One email always means one account.
- If someone has a verified email account and then uses Google with the same email, Google is linked to the same account and the password still works.
- If the email was never verified, Google is linked and the old password is removed, because a stranger may have set it.
- If the Google account came first, signing up with the same email never makes a second account. A password can be added only through an emailed link.
- An unverified Google email is never linked.
- Three wrong passwords in a row lock that email for 15 minutes.
- Accounts are disabled, never deleted.

### Permissions

| Action | Administrator | Case manager | Investigator | Forensic analyst |
|---|---|---|---|---|
| Manage accounts | Yes | No | No | No |
| Open a case | Depends on the role in the organization, not in a case: its owner and its case managers may (D-85) | Same | Same | Same |
| See a case | Only as a member | Yes | Yes | Yes |
| Add people, close, reopen or export | No | Yes | No | No |
| Register a new item of evidence | No | Yes | Yes | No |
| Add files, record hashes, write notes | No | Yes | Yes | Yes |
| Hand over an item | No | If holder | If holder | If holder |
| Write a report | No | No | Yes | Yes |
| Approve or return a report | No | Yes, but never one they wrote | No | No |

Changed by CR-09 on 2026-12-29: the case lead became the case manager, who also reviews reports. The reviewer role became the forensic analyst. Case roles belong to one case, so one person can be manager in one case and analyst in another. Someone outside a case gets 404, so they cannot learn that it exists. The server checks every rule. Hiding a button is not enough.

### States

- **Case:** Draft → Open → In review → Approved → Closed. A returned report moves it back to Open. A closed case can be reopened with a reason.
- **Handover:** Pending → Accepted, Rejected or Cancelled. Only one can be pending for each item.
- **Report:** Draft → In review → Approved or Returned. An approved report never changes; new work makes a new version.

### Evidence and custody

- An exhibit is a physical item. A digital file belongs to an exhibit. A phone has no hash; only a file has one.
- Files up to 500 MB can be uploaded. The server calculates the SHA-256 in small pieces. Larger images stay outside: a person types the hash, and the screen says CaseTrace did not calculate it.
- After an upload, read the file back from storage and compare the hash before saving the record.
- The holder changes only after the receiver accepts. The change and its custody entry are saved in one transaction.
- Custody entries are numbered for each case and linked by hashes. They can be added, never changed or deleted.
- Hash checks compare a file with its **first custody entry**, not only with the file table.
- A signed checkpoint stores the entry count and last hash when a report is approved and when a case closes. The signing key is kept outside the database.
- A case can close only if its report is approved, no handover is pending and every item has an outcome: returned, kept or disposed of.

### Storage

R2 is private. Object names contain only IDs, never a case title or person. Give a download link that lasts 60 seconds, after checking access. Set the boto3 options `request_checksum_calculation` and `response_checksum_validation` to `when_required`. Write `docs/R2_SETUP.md` and `docs/GOOGLE_SETUP.md` for us; never wait for these credentials.

### Export and checker

The ZIP contains `package.json` with the hash of every other file, `custody.json`, `evidence.json`, `checkpoints.json`, the approved PDF, `public_key.pem` and `package.sig`. The signature covers the exact bytes of `package.json`.

`python verify.py case.zip --fingerprint <key fingerprint>` checks the signature, every file, the whole custody chain and each checkpoint. It answers in plain sentences and names the wrong entry. Without a fingerprint, it warns that the key itself was not checked. It must say that it shows the record is unchanged, not that the record is true.

## 5. Tested starting code

This code passed on Django 5.1.15 and 5.2 with PostgreSQL 16. Use it, and explain it to us in `docs/CODE_TOUR.md`. Extend the models as needed, but keep the behaviour.

`backend/accounts/models.py`

```python
import uuid

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.db.models.functions import Lower


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create(self, email, password, **extra):
        if not email:
            raise ValueError("An email address is required")
        user = self.model(email=email.strip().lower(), **extra)
        user.set_password(password)  # None gives an unusable password
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._create(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.update(is_staff=True, is_superuser=True)
        return self._create(email, password, **extra)


class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = None
    email = models.EmailField("email address", unique=True)
    can_create_cases = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = UserManager()

    class Meta:
        constraints = [
            models.UniqueConstraint(Lower("email"), name="user_email_ci_unique"),
        ]

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)
```

Login settings, for `backend/config/settings.py`

```python
AUTH_USER_MODEL = "accounts.User"
AUTHENTICATION_BACKENDS = ["allauth.account.auth_backends.AuthenticationBackend"]
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]
ACCOUNT_USER_MODEL_USERNAME_FIELD = None
ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*"]
ACCOUNT_EMAIL_VERIFICATION = "mandatory"
ACCOUNT_RATE_LIMITS = {"login_failed": "3/15m/key"}
SOCIALACCOUNT_EMAIL_AUTHENTICATION = True
SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT = True
SOCIALACCOUNT_STORE_TOKENS = False
SOCIALACCOUNT_PROVIDERS = {
    "google": {
        "APPS": [
            {
                "client_id": os.environ.get("GOOGLE_CLIENT_ID", ""),
                "secret": os.environ.get("GOOGLE_CLIENT_SECRET", ""),
                "key": "",
            }
        ],
        "SCOPE": ["openid", "profile", "email"],
        "OAUTH_PKCE_ENABLED": True,
    }
}
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5173")
HEADLESS_ONLY = True
HEADLESS_CLIENTS = ("browser",)
HEADLESS_FRONTEND_URLS = {
    "account_confirm_email": FRONTEND_URL + "/verify-email/{key}",
    "account_reset_password": FRONTEND_URL + "/password/reset",
    "account_reset_password_from_key": FRONTEND_URL + "/password/reset/{key}",
    "account_signup": FRONTEND_URL + "/signup",
    "socialaccount_login_error": FRONTEND_URL + "/login?error=google",
}
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.db.DatabaseCache",
        "LOCATION": "django_cache",
    }
}
```

Add the apps `allauth`, `allauth.account`, `allauth.socialaccount`, `allauth.socialaccount.providers.google`, `allauth.usersessions` and `allauth.headless`. Add the middleware `allauth.account.middleware.AccountMiddleware` and `allauth.usersessions.middleware.UserSessionsMiddleware`. Add `accounts/` for `allauth.urls` and `_allauth/` for `allauth.headless.urls`. Run `createcachetable`, because the login lock uses the database cache. Make `createsuperuser` also save a verified email address, or the administrator cannot log in. Start Google login with a real form POST to `/_allauth/browser/v1/auth/provider/redirect`, not a fetch call.

`backend/custody/services.py`

```python
import hashlib
import json

from django.db import transaction
from django.utils import timezone

from .models import Case, CustodyEntry

GENESIS = "0" * 64


def canonical(payload: dict) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )


def entry_payload(entry) -> dict:
    return {
        "v": 1,
        "case": str(entry.case_id),
        "sequence": entry.sequence,
        "action": entry.action,
        "actor": str(entry.actor_id),
        "occurred_at": entry.occurred_at.isoformat(timespec="microseconds"),
        "details": entry.details,
        "prev_hash": entry.prev_hash,
    }


@transaction.atomic
def append_entry(*, case_id, action, actor, details=None) -> CustodyEntry:
    # Locking the case row serialises writers, so a chain can never fork.
    Case.objects.select_for_update().get(pk=case_id)
    last = CustodyEntry.objects.filter(case_id=case_id).order_by("-sequence").first()
    entry = CustodyEntry(
        case_id=case_id,
        sequence=last.sequence + 1 if last else 1,
        action=action,
        actor=actor,
        occurred_at=timezone.now(),
        details=details or {},
        prev_hash=last.entry_hash if last else GENESIS,
    )
    entry.entry_hash = hashlib.sha256(canonical(entry_payload(entry))).hexdigest()
    entry.save(force_insert=True)
    return entry


def verify_chain(case_id) -> dict:
    prev, expected = GENESIS, 1
    for e in CustodyEntry.objects.filter(case_id=case_id).order_by("sequence"):
        digest = hashlib.sha256(canonical(entry_payload(e))).hexdigest()
        if e.sequence != expected or e.prev_hash != prev or e.entry_hash != digest:
            return {"valid": False, "broken_at": e.sequence}
        prev, expected = e.entry_hash, expected + 1
    return {"valid": True, "count": expected - 1, "head": prev}
```

`backend/custody/migrations/0002_append_only.py`

```python
from django.db import migrations

FORWARD = """
CREATE FUNCTION custody_reject_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'custody entries are append-only';
END $$;
CREATE TRIGGER custody_append_only
BEFORE UPDATE OR DELETE ON custody_custodyentry
FOR EACH ROW EXECUTE FUNCTION custody_reject_change();
"""
REVERSE = """
DROP TRIGGER custody_append_only ON custody_custodyentry;
DROP FUNCTION custody_reject_change();
"""


class Migration(migrations.Migration):
    dependencies = [("custody", "0001_initial")]
    operations = [migrations.RunSQL(FORWARD, REVERSE)]
```

Do not add a TRUNCATE trigger, because it breaks Django's transaction tests.

`backend/scripts/check_migration_conflicts.py`

```python
"""Fail when an app has more than one leaf migration (two branches added one each)."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

from django.db.migrations.loader import MigrationLoader  # noqa: E402

conflicts = MigrationLoader(None).detect_conflicts()
for app, names in sorted(conflicts.items()):
    print(f"::error::Migration conflict in {app}: {', '.join(sorted(names))}")
sys.exit(1 if conflicts else 0)
```

`backend/tests/test_core.py`

```python
import re
import threading

import pytest
from allauth.account.models import EmailAddress
from allauth.core import context
from allauth.socialaccount.adapter import get_adapter
from allauth.socialaccount.helpers import complete_social_login
from allauth.socialaccount.models import SocialAccount, SocialLogin
from django.contrib.auth.models import AnonymousUser
from django.contrib.messages.middleware import MessageMiddleware
from django.contrib.sessions.middleware import SessionMiddleware
from django.db import DatabaseError, connection, transaction

from accounts.models import User
from custody.models import Case, CustodyEntry
from custody.services import append_entry, verify_chain

PASSWORD = "a-long-test-passphrase-1"


def google_login(rf, email, verified=True, uid="g-1"):
    request = rf.get("/")
    SessionMiddleware(lambda r: None).process_request(request)
    MessageMiddleware(lambda r: None).process_request(request)
    request.user = AnonymousUser()
    provider = get_adapter().get_provider(request, "google")
    login = SocialLogin(
        provider=provider,
        user=User(email=email),
        account=SocialAccount(provider="google", uid=uid),
        email_addresses=[EmailAddress(email=email, verified=verified, primary=True)],
    )
    with context.request_context(request):
        complete_social_login(request, login)
    return request


def local_user(email, verified):
    user = User.objects.create_user(email, PASSWORD)
    EmailAddress.objects.create(user=user, email=email, verified=verified, primary=True)
    return user


@pytest.mark.django_db
def test_google_joins_verified_account_and_keeps_password(rf):
    user = local_user("ali@example.com", verified=True)
    google_login(rf, "Ali@Example.com")
    user.refresh_from_db()
    assert User.objects.count() == 1
    assert SocialAccount.objects.get().user_id == user.pk
    assert user.check_password(PASSWORD)


@pytest.mark.django_db
def test_google_wipes_password_set_before_email_was_verified(rf):
    user = local_user("victim@example.com", verified=False)
    google_login(rf, "victim@example.com")
    user.refresh_from_db()
    assert User.objects.count() == 1
    assert not user.has_usable_password()


@pytest.mark.django_db
def test_unverified_google_email_never_joins(rf):
    local_user("ali@example.com", verified=True)
    google_login(rf, "ali@example.com", verified=False)
    assert not SocialAccount.objects.filter(user__email="ali@example.com").exists()


@pytest.mark.django_db
def test_new_google_user_has_no_username():
    assert "username" not in {f.name for f in User._meta.get_fields()}


@pytest.mark.django_db
def test_custody_rows_are_append_only():
    user = User.objects.create_user("a@example.com")
    case = Case.objects.create(title="t")
    append_entry(case_id=case.pk, action="RECEIVED", actor=user)
    for sql in ("UPDATE custody_custodyentry SET action='X'", "DELETE FROM custody_custodyentry"):
        with pytest.raises(DatabaseError), transaction.atomic(), connection.cursor() as c:
            c.execute(sql)
    assert verify_chain(case.pk)["valid"]


@pytest.mark.django_db(transaction=True)
def test_fifty_parallel_writers_make_one_chain():
    user = User.objects.create_user("a@example.com")
    case = Case.objects.create(title="t")

    def write():
        try:
            append_entry(case_id=case.pk, action="VIEWED", actor=user)
        finally:
            connection.close()

    threads = [threading.Thread(target=write) for _ in range(50)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert CustodyEntry.objects.count() == 50
    assert verify_chain(case.pk)["count"] == 50


@pytest.mark.django_db
def test_google_first_user_can_add_password_by_emailed_link(rf, client, mailoutbox):
    google_login(rf, "sara@example.com")
    user = User.objects.get()
    assert not user.has_usable_password()
    base = "/_allauth/browser/v1/auth/"
    client.post(
        base + "signup",
        {"email": "sara@example.com", "password": PASSWORD},
        content_type="application/json",
    )
    assert User.objects.count() == 1  # signing up again never makes a second account
    user.refresh_from_db()
    assert not user.has_usable_password()  # and never sets a password directly
    mailoutbox.clear()
    client.post(
        base + "password/request",
        {"email": "sara@example.com"},
        content_type="application/json",
    )
    key = re.search(r"/password/reset/(\S+)", mailoutbox[0].body).group(1)
    client.post(
        base + "password/reset",
        {"key": key, "password": PASSWORD},
        content_type="application/json",
    )
    user.refresh_from_db()
    assert user.check_password(PASSWORD)
    assert SocialAccount.objects.get().user_id == user.pk


@pytest.mark.django_db
def test_three_wrong_passwords_lock_the_account(client):
    local_user("ali@example.com", verified=True)
    url = "/_allauth/browser/v1/auth/login"

    def login(password):
        data = {"email": "ali@example.com", "password": password}
        return client.post(url, data, content_type="application/json").status_code

    for _ in range(3):
        assert login("wrong-password") == 400
    assert login(PASSWORD) != 200  # even the right password is refused during the lock
```

`.github/workflows/ci.yml`

```yaml
name: CI

on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

env:
  DJANGO_SETTINGS_MODULE: config.settings
  DJANGO_SECRET_KEY: ci-only-not-a-secret
  POSTGRES_DB: casetrace
  POSTGRES_USER: casetrace
  POSTGRES_PASSWORD: ci-only
  POSTGRES_HOST: localhost
  STORAGE_BACKEND: local

jobs:
  backend:
    name: Style, migrations and tests
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_DB: casetrace
          POSTGRES_USER: casetrace
          POSTGRES_PASSWORD: ci-only
        ports: ["5432:5432"]
        options: >-
          --health-cmd "pg_isready -U casetrace"
          --health-interval 5s --health-timeout 5s --health-retries 10
    defaults:
      run:
        working-directory: backend
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -r requirements.txt
      - run: black --check -l 100 .
      - run: flake8 .
      - name: Two branches must not add rival migrations
        run: python scripts/check_migration_conflicts.py
      - name: Models and migrations must match
        run: python manage.py makemigrations --check --dry-run
      - name: Apply every migration to an empty database
        run: python manage.py migrate --noinput
      - run: pytest --cov --cov-report=term-missing --cov-fail-under=80

  security:
    name: Security checks
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install bandit semgrep pip-audit
      - run: bandit -ll -r backend -x backend/tests
      - run: >-
          semgrep scan --error --metrics=off --config .semgrep/casetrace.yml
          --config p/django --config p/python --config p/react --config p/secrets
      # Django 5.1 has known vulnerabilities with no 5.1 fix.
      # Remove continue-on-error after the upgrade to 5.2 (change request CR-02).
      - name: Known vulnerabilities in packages
        run: pip-audit -r backend/requirements.txt
        continue-on-error: true

  frontend:
    name: Front end
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: frontend
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 22
          cache: npm
          cache-dependency-path: frontend/package-lock.json
      - run: npm ci
      - run: npm run lint
      - run: npm run typecheck
      - run: npm test -- --run
      - run: npm run build
```

`.github/workflows/cd.yml`

```yaml
name: CD

on:
  workflow_run:
    workflows: [CI]
    types: [completed]
    branches: [main]

permissions:
  contents: read
  packages: write

jobs:
  image:
    name: Build and store the Docker image
    if: github.event.workflow_run.conclusion == 'success' && github.event.workflow_run.event == 'push'
    runs-on: ubuntu-latest
    env:
      COMMIT: ${{ github.event.workflow_run.head_sha }}
      REPO: ${{ github.repository }}
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.workflow_run.head_sha }}
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - name: Build and push
        run: |
          image="ghcr.io/${REPO,,}:${COMMIT}"
          docker build -t "$image" .
          docker push "$image"
```

`.semgrep/casetrace.yml`

```yaml
rules:
  - id: custody-write-outside-service
    languages: [python]
    severity: ERROR
    message: Custody entries may only be written by custody/services.py append_entry().
    paths:
      exclude: ["**/custody/services.py", "**/migrations/**"]
    pattern-either:
      - pattern: CustodyEntry(...)
      - pattern: CustodyEntry.objects.create(...)
      - pattern: CustodyEntry.objects.bulk_create(...)
      - pattern: CustodyEntry.objects.filter(...).update(...)
      - pattern: CustodyEntry.objects.filter(...).delete(...)
```

Both workflow files pass actionlint. Check that every command matches the project before finishing. If a Semgrep pack is not available, use the closest one and note it.

## 6. Requirements we must show

Write `docs/01_SRS.md` using exactly these ideas from our course:

1. **User requirements:** short, high-level sentences for customers. They say what is needed, never how it is built.
2. **System requirements:** detailed, numbered sentences with "shall" for developers. Each one names the user requirement it comes from.
3. In both levels, separate **service requirements** (what the system provides) from **constraint requirements** (limits and rules).
4. Show one rule at three levels: requirement, specification and design.
5. Write the handover rule in **four notations**: natural language, structured natural language, sequence diagram and mathematics.
6. Structured descriptions for the six main functions: function, inputs, source, outputs, destination, action, requires, precondition, postcondition, side effects.
7. Use cases, actors and system boundary, with one correct `include` and one correct `extend`.
8. User stories with priority, estimate and acceptance conditions.
9. A traceability table: user requirement → system requirement → story → code → test.

Constraints to include: 95% of ordinary requests finish within 3 seconds with 20 users; works in current Chrome, Edge and Firefox on Windows and Android; only case members see a case; the main screens work by keyboard.

## 7. Diagrams

Write each diagram in Mermaid, in `docs/diagrams/`, with one sentence saying what it shows. Keep each one small enough for a slide. They must match the final code.

**Needed:** context model, use case, activity (whole case), sequence (handover, login lock, export), class with generalization and aggregation, state (case, handover), component, deployment, package, and the database diagram.

**Only if we ask for all 14 UML types:** object, communication, composite structure, profile, timing and interaction overview.

In the class diagram, `EvidenceItem` is abstract, and `Exhibit` and `DigitalFile` are kinds of it. A `Case` has evidence items, shown as aggregation. Mermaid has no real use case, component or deployment shapes, so also list the parts of those three diagrams, so we can redraw them in StarUML.

## 8. Course topics to cover

`docs/COURSE_MAP.md` lists every topic below with: where the project shows it, the file to open, and a two-sentence explanation. Mark each one as **Used**, **Compared** (explained but not chosen) or **For the team to do**.

- **Chapter 2, processes:** four process activities; products, roles, pre- and postconditions; plan-driven and agile; waterfall; formal development; incremental; integration and configuration; RUP; spiral; development tools; feasibility study; elicitation, specification and validation; design inputs, activities and outputs; implementation, testing and debugging; verification and validation; component, system and customer testing; V-model; beta testing; evolution; rework, change anticipation and change tolerance; prototyping; incremental delivery; refactoring; improvement cycle and metrics; five maturity levels.
- **Chapter 3, agile:** plan-based and agile development; agile principles; XP release cycle; stories, tasks and estimates; test-first; pair programming; continuous integration; tool support; Scrum roles, backlogs, planning, daily scrum, shippable increment, review and retrospective; distributed Scrum; system, team and organisation factors.
- **Chapter 4, requirements:** everything in section 6.
- **Chapter 5, models:** external, interaction, structural and behavioural views; class parts and multiplicity; events and states; generalization; aggregation; model-driven architecture (CIM, PIM, PSM); 14 UML types.
- **Chapter 8, testing:** showing requirements are met and finding bugs; inputs that cause wrong behaviour and outputs that reveal it; inspections; test case, data, result and report; development, release and user testing; unit, component and system testing; setup, call and assertion; partition and boundary; guideline-based; requirements-based; scenario-based; acceptance testing.
- **Chapter 9, evolution:** development and evolution spiral; development, evolution, servicing and retirement; change identification; impact analysis; release planning; emergency repair; six legacy system elements; business value and quality; fault repair, platform adaptation and enhancement; maintenance effort; reengineering and its cost.
- **Assignment 4, secure coding:** defensive programming; assertions and exceptions; safe logging; CWE; PEP 8; black, flake8 and pre-commit; Bandit and SAST; secure review checklist; type hints, docstrings and named constants.

If a topic does not fit the software honestly, explain it in the document. Do not add a feature just to use a topic.

## 9. Secure software engineering

This part prepares us for our next course. Keep each file to one or two pages.

- `docs/05_SECURITY.md`: what we protect, who might attack, a STRIDE table with about ten threats, and the defence and test for each.
- Four **misuse cases**, such as "an investigator tries to approve their own report".
- Security requirements, numbered and included in the traceability table.
- Design principles, each with one example from our code: least privilege, separation of duties, defence in depth, deny by default, fail safely, keep it simple, never trust input.
- A weakness table with the CWE number, our defence and our test: CWE-89, CWE-79, CWE-639, CWE-434, CWE-532, CWE-798.
- One safe demonstration in `docs/demos/`: a small vulnerable function beside the fixed one, with a test that shows the difference. Never put vulnerable code in the application.

Coding rules: check every input on the server; use exceptions for user mistakes and assertions only in tests; never use a bare `except`; show users a plain message and a reference number, never a stack trace; never log passwords, session keys, evidence content or report text.

## 10. Testing

- Write the test first for login joining, handover, approval, case access and custody. Show us one example failing, then passing.
- Test names say the rule, such as `test_author_cannot_approve_own_report`.
- Partition and boundary tests: file size 0, 1 byte, the limit, and the limit plus 1 byte, using a small limit in tests; password length 11, 12 and 30; failed logins 2 and 3.
- Guideline tests: empty, too long, wrong type, double click on Accept.
- Access test: every case address, for every role and for an outsider.
- One system test runs the whole story in section 2 through the API and then runs the checker.
- Attack tests on the export: edited, deleted, added and reordered entry; removed last entry; changed report; replaced key; and a chain rebuilt by someone who can edit the database.
- `docs/06_TEST_REPORT.md` has: test case, data, expected result, actual result, status, remarks. Fill it only from real runs.

## 11. Stages

### Stage 1: plan and design. No application code

Make these in `docs/`:

- `00_PROJECT_PLAN.md`: problem, goals, scope, one-page feasibility study, chosen process and why, comparison with waterfall, reuse, RUP and spiral, sprint plan, roles, risks.
- `01_SRS.md`: section 6.
- `02_DESIGN.md`: architecture, modules, database tables, interface agreement (address, input, output, errors), screens and what each does.
- `diagrams/`, `05_SECURITY.md`, `COURSE_MAP.md`.
- `BACKLOG.md`: stories in priority order, about 25, with estimates in points.
- `DEFENCE_1.md`: a five-minute explanation of the whole design in simple English, and 15 likely questions with short answers.

Then check your own work: every feature has requirements, every requirement has a planned test, names are the same in every file, and nothing outside section 2 slipped in. Fix what you find. **Stop and wait for `approved`.**

### Stage 2: front-end prototype

Build every screen in React with sample data from the `api` folder: login, sign-up, dashboard, cases, new case, case, register evidence, evidence, handover, write report, review report, close and export, users. Each screen has loading, empty and error views, and works at phone width.

Make the prototyping plan and an empty evaluation form for five people and three tasks. **Stop**, so that we can run the test. We give you the results, and you change the design documents and screens to match.

### Stage 3: accounts and cases

Set up Django, PostgreSQL, CI, the pre-commit hook and the login code. Add cases, members and permissions. Replace the sample data on these screens with real requests.

### Stage 4: evidence and storage

Exhibits, photos, files, hashes, local storage and R2. Test R2 with moto.

### Stage 5: handover and custody

The most important stage. Show the test-first steps clearly in the commits. Include two people accepting at the same moment.

### Stage 6: notes, reports and review

Notes, report versions, comments, approval, and the PDF.

### Stage 7: export, checker and release 1.0

Signing, export, checker, full story test and attack tests. Add `python manage.py seed_demo` with invented data. Write the README, user manual, installation guide and release notes.

### Stage 8: evolution

Show Chapter 9 with real changes, each with a change request, impact analysis, tests and release note:

1. `CR-01`, enhancement: remind the receiver when a handover has waited 24 hours.
2. `CR-02`, platform adaptation: upgrade from Django 5.1 to 5.2 and Django REST Framework to 3.18, then make the package check in CI blocking.
3. `CR-03`, emergency repair exercise: on a practice branch, add a small access bug, find it with a test, fix it as a hotfix, then do the full review afterwards. Never merge the bug into the main branch.

Also write one page on the old paper and Excel system, marked as an assumption until we interview someone.

### Stage 9: review and defence pack

Review the finished project as a strict examiner who has not seen it before. Use a fresh subagent if you can. Look for missing requirements, security holes, wrong diagrams, unclear code and anything too complex to explain. Write `docs/REVIEW.md` with severity, file, problem and fix. Fix everything critical, high or medium, with a test, then review again once.

Then make:

- `DEFENCE_FINAL.md`: a 10-minute demonstration script. It ends with the professor changing one letter in an exported file and the checker finding it.
- `VIVA.md`: 50 questions with answers of two or three sentences, grouped by chapter.
- `CODE_TOUR.md`: one request followed from the button to the database and back, with file names.
- `LEARNING_TASKS.md`: ten small changes we can make ourselves, from easy to hard, with hints and no solutions.

## 12. For our next projects

In `templates/`, keep blank copies we can reuse: project plan, SRS, user story, threat model, misuse case, test report, change request, secure pull request checklist, coding standard, sprint review and retrospective.

In `docs/REUSE_GUIDE.md`, explain in two pages which parts of CaseTrace can be copied into another Django project, such as login, permissions, CI and storage, and which should not be copied.

## 13. Each story is finished only when

- its tests pass, and black, flake8, Bandit and the migration checks are clean
- the screen works in the browser
- the traceability table, diagrams and course map still match the code
- it is explained in one short paragraph we can say aloud

Start now with stage 1. Do not write application code. Stop when the design is ready for our approval.
