from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from store.services import sms


class Command(BaseCommand):
    help = "Send a test SMS to ADMIN_SMS_PHONES."

    def handle(self, *args, **options):
        if not (settings.ARKESEL_API_KEY and settings.ADMIN_SMS_PHONES):
            raise CommandError("Set ARKESEL_API_KEY and ADMIN_SMS_PHONES in .env first.")
        try:
            result = sms.send(settings.ADMIN_SMS_PHONES, "Datanetgh test: SMS alerts are working.")
        except sms.SmsError as exc:
            raise CommandError(str(exc))
        note = " (SANDBOX: nothing reaches your phone)" if settings.ARKESEL_SANDBOX else ""
        self.stdout.write(f"Accepted by Arkesel{note}: {result}")
