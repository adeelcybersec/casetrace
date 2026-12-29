"""Now that every case has one, a case cannot be without an organization.

This is a step of its own, because PostgreSQL cannot change the table in the same
transaction that filled it.
"""

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("cases", "0005_organization")]

    operations = [
        migrations.AlterField(
            model_name="case",
            name="organization",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="cases",
                to="organizations.organization",
            ),
        ),
    ]
