# Installation guide

## 1. On your own computer

You need Python 3.12, Node.js 22 and Docker Desktop.

1. Copy `.env.example` to `.env`. Replace every `change-me` with a long random text. Never commit `.env`.
2. In the main folder, run `docker compose up -d`. This starts PostgreSQL.
3. In `backend`, make and start a virtual environment, then run `pip install -r requirements.txt`.
4. In `backend`, run these once:

   | Command | Why |
   |---|---|
   | `python manage.py migrate` | Makes the tables |
   | `python manage.py createcachetable` | Makes the table that counts wrong passwords |
   | `python manage.py make_signing_key` | Makes the key that signs records. Write down the fingerprint. |
   | `python manage.py createsuperuser` | Makes an administrator |
   | `python manage.py seed_demo` | Optional. Adds invented people and cases, and prints their password. |
   | `python manage.py seed_demo --many` | Optional. Adds 29 more cases over a year, for the charts. `--for <email>` puts that person in them. |
   | `python manage.py seed_organizations` | Optional. Adds two invented organizations with every role. |

5. Run `python manage.py runserver`.
6. In `frontend`, run `npm ci` and then `npm run dev`. Open http://localhost:5173.

Emails are printed in the window of the server while `EMAIL_HOST` is empty. Copy the link from there. To send real emails, see section 6 of `docs/HOW_TO_USE.md`. While developing, `EMAIL_VERIFICATION=off` in `.env` skips the email link.

## 2. As one Docker image

```bash
docker build -t casetrace .
docker run -d --name casetrace --env-file .env -e DJANGO_DEBUG= -e FRONTEND_URL=http://localhost:8001 -e POSTGRES_HOST=host.docker.internal -v casetrace-data:/data -p 127.0.0.1:8001:8000 casetrace
docker exec casetrace python manage.py migrate
docker exec casetrace python manage.py createcachetable
docker exec casetrace python manage.py make_signing_key
docker exec -it casetrace python manage.py createsuperuser
```

Open http://localhost:8001. While `EMAIL_HOST` is empty, `docker logs casetrace` shows the emails with their links. `seed_demo` does not work here, because it is only for development. On a demonstration copy, `docker exec -e ALLOW_DEMO_DATA=1 casetrace python manage.py seed_organizations` adds invented data. The volume `casetrace-data` holds the files and the signing key.

### With the Windows installer

`CaseTrace-Setup-1.5.0.exe` does the steps above for you. It needs Docker Desktop, and it is for one computer only.

1. Run the setup file. It is not signed, so Windows may warn you about an unknown publisher.
2. At the end, choose "Create an administrator" and type an email and a password.
3. Open CaseTrace from the desktop. The address is http://localhost:8001.

The Start menu also has "Show emails" (for the links that confirm an account) and "Stop CaseTrace". The secrets are made on your computer, in `%LOCALAPPDATA%\Programs\CaseTrace\.env`. Keep that file, because the database only opens with its password.

Uninstalling keeps the cases, the files, the signing key and `.env`. To delete the cases too, which cannot be undone, run `docker volume rm casetrace-app_postgres casetrace-app_data` after uninstalling.

To build the setup file, install Inno Setup 6, commit your work, and run `installer\build.ps1`.

## 3. Before other people use it

For hosting on Railway, follow `docs/DEPLOY_RAILWAY.md`.

- **HTTPS.** Without `DJANGO_DEBUG`, login cookies are sent only over HTTPS. Put a server such as Caddy or nginx in front, let it send `X-Forwarded-Proto`, and set `DJANGO_BEHIND_PROXY=1`. Do not set this without such a server, because a visitor could then lie about their address.
- **Addresses.** Set `DJANGO_ALLOWED_HOSTS` and `FRONTEND_URL` to the real address.
- **Email.** Set the `EMAIL_` values. Without them, nobody can confirm an account.
- **Files.** `docs/R2_SETUP.md`. **Google login.** `docs/GOOGLE_SETUP.md`.
- **Signing key.** Keep a copy in a safe place, away from the database. Without it, no old record can be signed again. Give the fingerprint to outsiders on paper or by phone, never inside the exported file.
- **Reminders.** Run `python manage.py send_reminders` every hour, for example by cron.
- **Backup.** Copy the database, the files and the key. Try to restore them once.

Nobody has done section 3 with a real server yet: TO BE FILLED BY THE TEAM.

## 4. If something fails

| What you see | What to do |
|---|---|
| "connection refused" from the database | Start Docker Desktop, then `docker compose up -d` |
| Every page takes two seconds | Set `POSTGRES_HOST=127.0.0.1`, not `localhost` |
| "The server cannot be reached" | Start `python manage.py runserver` |
| A message with a reference number | Search for the number in the server window |
| Approving fails and the log speaks of a signing key | Run `python manage.py make_signing_key` |
