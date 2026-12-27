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

5. Run `python manage.py runserver`.
6. In `frontend`, run `npm ci` and then `npm run dev`. Open http://localhost:5173.

Emails are printed in the window of the server while `EMAIL_HOST` is empty. Copy the link from there.

## 2. As one Docker image

```bash
docker build -t casetrace .
docker run -d --name casetrace --env-file .env -e DJANGO_DEBUG= -e FRONTEND_URL=http://localhost:8001 -e POSTGRES_HOST=host.docker.internal -v casetrace-data:/data -p 127.0.0.1:8001:8000 casetrace
docker exec casetrace python manage.py migrate
docker exec casetrace python manage.py createcachetable
docker exec casetrace python manage.py make_signing_key
docker exec -it casetrace python manage.py createsuperuser
```

Open http://localhost:8001. While `EMAIL_HOST` is empty, `docker logs casetrace` shows the emails with their links. `seed_demo` does not work here, because it is only for development. The volume `casetrace-data` holds the files and the signing key.

## 3. Before other people use it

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
