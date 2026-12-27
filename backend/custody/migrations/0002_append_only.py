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
