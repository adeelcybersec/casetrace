"""Every case now belongs to an organization.

Data made before organizations existed is put into one organization, so nothing is lost:
whoever could open cases becomes a case manager, the first of them the owner, and everyone
else a team member. Site administrators stay outside, because they run the site and are
not part of a team.
"""

import django.db.models.deletion
from django.db import migrations, models

FIRST_NAME = "First organization"


def into_one_organization(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    Case = apps.get_model("cases", "Case")
    Organization = apps.get_model("organizations", "Organization")
    Membership = apps.get_model("organizations", "Membership")
    people = list(User.objects.filter(is_staff=False).order_by("date_joined"))
    if not people:
        return
    openers = [one for one in people if one.can_create_cases]
    owner = (openers or people)[0]
    organization = Organization.objects.create(name=FIRST_NAME, created_by=owner)
    for one in people:
        role = "OWNER" if one == owner else "MANAGER" if one.can_create_cases else "MEMBER"
        Membership.objects.create(user=one, organization=organization, role=role)
    Case.objects.update(organization=organization)


class Migration(migrations.Migration):
    dependencies = [
        ("cases", "0004_details_category_priority"),
        ("organizations", "0001_initial"),
        ("accounts", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="case",
            name="organization",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="cases",
                to="organizations.organization",
            ),
        ),
        migrations.RunPython(into_one_organization, migrations.RunPython.noop),
    ]
