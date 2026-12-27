"""Email each person whose handover has waited 24 hours. Run it every hour, for example by cron."""

from django.core.management.base import BaseCommand

from custody.handovers import send_reminders


class Command(BaseCommand):
    help = "Remind receivers of handovers that wait too long"

    def handle(self, *args, **options):
        self.stdout.write(f"Reminders sent: {send_reminders()}")
