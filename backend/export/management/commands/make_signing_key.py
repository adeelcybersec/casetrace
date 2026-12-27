"""Make the key that signs checkpoints and exports. Run it once for each installation."""

from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from export.signing import fingerprint, make_key_file


class Command(BaseCommand):
    help = "Make the signing key"

    def handle(self, *args, **options):
        path = Path(settings.SIGNING_KEY_FILE)
        try:
            make_key_file(path)
        except FileExistsError as error:
            raise CommandError(f"{path} already exists. It was not changed.") from error
        self.stdout.write(f"Key saved in {path}. Make a safe copy of it.")
        self.stdout.write(f"Fingerprint: {fingerprint()}")
