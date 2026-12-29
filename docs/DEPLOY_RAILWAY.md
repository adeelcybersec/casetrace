# Put CaseTrace on Railway

Railway builds the `Dockerfile`. It no longer reads a `railway.json` file, so its settings are entered on the site. GitHub Actions still runs every test.

1. Make a project on railway.com from the GitHub repository `adeelcybersec/casetrace`.
2. Add a PostgreSQL database to the project.
3. Add a volume to the CaseTrace service, with the mount path `/data`. It holds the files and the signing key.
4. In the service's settings, make a public domain with port 8080, turn on "Wait for CI", set the start command to `sh scripts/start.sh`, and set the health check path to `/login`.
5. Set these variables on the service:

   | Name | Value |
   |---|---|
   | `DJANGO_SECRET_KEY` | A new long random text, not the one from your computer |
   | `DJANGO_ALLOWED_HOSTS` | `${{RAILWAY_PUBLIC_DOMAIN}},healthcheck.railway.app` |
   | `FRONTEND_URL` | `https://${{RAILWAY_PUBLIC_DOMAIN}}` |
   | `DJANGO_BEHIND_PROXY` | `1` |
   | `STORAGE_BACKEND` | `local` |
   | `POSTGRES_HOST` | `${{Postgres.PGHOST}}` |
   | `POSTGRES_PORT` | `${{Postgres.PGPORT}}` |
   | `POSTGRES_DB` | `${{Postgres.PGDATABASE}}` |
   | `POSTGRES_USER` | `${{Postgres.PGUSER}}` |
   | `POSTGRES_PASSWORD` | `${{Postgres.PGPASSWORD}}` |
   | `RAILWAY_RUN_UID` | `0` (only `scripts/start.sh` uses root, to take over the disk) |
   | `ALLOW_DEMO_DATA` | `1` (only on a demonstration copy) |
   | `PORT` | `8080` |

6. After the first start, open a shell on the service and run `setpriv --reuid=casetrace --regid=casetrace --init-groups python manage.py seed_organizations`. Write down the password it prints.
7. Make a safe copy of `/data/signing_key.pem`. Without it, older signatures cannot be made again.

Railway blocks SMTP on every plan below Pro, so new people cannot confirm their email there. The invented people can log in, because their addresses are already confirmed.
