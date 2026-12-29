"""Who may open cases now comes from the role in the organization (organizations.Membership)."""

from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0001_initial"),
        # That migration reads this field to give each person their organization role.
        ("cases", "0005_organization"),
    ]

    operations = [migrations.RemoveField(model_name="user", name="can_create_cases")]
