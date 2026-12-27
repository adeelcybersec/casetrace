# What to reuse in the next Django project

## Copy these

| Part | Files | What to change |
|---|---|---|
| Project start | `docker-compose.yml`, `.env.example`, `.gitattributes`, `backend/pyproject.toml`, `backend/.flake8` | Names and passwords |
| Accounts | `backend/accounts/`, `backend/config/inputs.py`, the allauth part of `settings.py`, `docs/GOOGLE_SETUP.md` | Remove `can_create_cases`. In `accounts/views.py`, remove `leads_a_case`, which comes from `cases`. |
| Errors | `backend/config/errors.py`, `login.py`, `logs.py` | Nothing |
| Permissions | The idea of `cases/permissions.py`: one function that answers 404 or 403 | Replace "case" with your own main thing, such as a project or a class |
| Access test | `backend/tests/test_access.py` | The table of addresses. Keep the test that fails when an address is missing. |
| File storage | `backend/evidence/storage.py`, `docs/R2_SETUP.md` | The object names |
| Requests from React | `frontend/src/api/http.ts`, `frontend/src/components/` | Nothing, or the colours |
| CI | `.github/workflows/ci.yml`, `.pre-commit-config.yaml` | The Semgrep rule about custody |
| Image | `Dockerfile`, `.dockerignore` | The user name |
| Forms | `templates/` | Nothing |

**How to copy safely.** Copy one part, run it, and write one test before you copy the next. Do not copy a part that nobody in the team can explain. Copy the package versions as a start, then run `pip-audit`, because a safe version of today may be unsafe next year.

## Copy the idea, not the code

- **Lock, read again, check, act.** Use this whenever two people can change the same thing. `lock_pending` in `custody/handovers.py` is a short example.
- **Services hold the rules.** Even a small project becomes easier to test when a view only checks and answers.
- **One change request for each change**, with an impact analysis.

## Do not copy these

| Part | Why not |
|---|---|
| The hash chain and the append-only trigger | Most projects need a normal log. A chain makes every correction harder, because nothing can be deleted. |
| Signed checkpoints, export and checker | They are useful only when an outsider must check the data without trusting you. A signing key is one more secret to protect. |
| The five states of a case | They describe forensic work. Draw your own state diagram first. |
| `docs/` text | An SRS copied from another project describes the wrong system. Use the empty forms. |
| `seed_demo` | The data belongs to this story. Copy only the two safety rules: development only, and a random password. |
| `docs/demos/` | It holds weak code on purpose. |

## Before you use a copied part for real people

1. Is `DJANGO_DEBUG` empty?
2. Is every secret new, and outside Git?
3. Does the access test cover every address?
4. Is every package free of known weaknesses?
5. Have you tried to restore a backup?
6. Which personal data do you store, and may you?
