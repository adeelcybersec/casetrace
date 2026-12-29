from django.db import migrations

# The Google login is gone, so its tables no longer have a model. They point at accounts, and
# would stop "manage.py flush".
DROP_GOOGLE_TABLES = """
DROP TABLE IF EXISTS socialaccount_socialtoken;
DROP TABLE IF EXISTS socialaccount_socialaccount;
DROP TABLE IF EXISTS socialaccount_socialapp;
"""


class Migration(migrations.Migration):
    dependencies = [("accounts", "0003_user_email_notifications")]

    operations = [
        migrations.RemoveField(model_name="user", name="email_notifications"),
        migrations.RunSQL(DROP_GOOGLE_TABLES, migrations.RunSQL.noop),
    ]
