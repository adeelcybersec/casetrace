#!/bin/sh
# Starts CaseTrace on a hosted server: prepares the database, then runs the web server.
set -e

# A hosted disk belongs to root. Give it to casetrace, then go on without root's rights.
if [ "$(id -u)" = 0 ]; then
    chown -R casetrace:casetrace /data
    # gunicorn keeps a small file in the home folder, and root's home is closed to casetrace.
    export HOME=/home/casetrace
    exec setpriv --reuid=casetrace --regid=casetrace --init-groups sh "$0"
fi

python manage.py migrate --noinput
python manage.py createcachetable
# A new key would make every older signature fail, so make one only the first time.
[ -f "$SIGNING_KEY_FILE" ] || python manage.py make_signing_key
exec gunicorn config.wsgi --bind "0.0.0.0:${PORT:-8000}" --workers 2 --threads 8 --timeout 300
