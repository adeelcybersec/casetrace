from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("custody", "0004_handover_reminded_at")]

    operations = [migrations.RemoveField(model_name="handover", name="reminded_at")]
