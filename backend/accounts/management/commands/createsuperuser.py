"""Make an administrator. It also saves a verified email address, or they could not log in."""

from allauth.account.models import EmailAddress
from django.contrib.auth.management.commands import createsuperuser

from accounts.models import User


class Command(createsuperuser.Command):
    def handle(self, *args, **options):
        super().handle(*args, **options)
        for user in User.objects.filter(is_superuser=True, emailaddress__isnull=True):
            EmailAddress.objects.create(user=user, email=user.email, verified=True, primary=True)
