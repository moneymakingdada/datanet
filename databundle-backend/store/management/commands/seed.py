from django.core.management.base import BaseCommand

from store.models import Bundle, Network


class Command(BaseCommand):
    help = "Create the networks and inactive sample bundles. Set real prices, then activate."

    def handle(self, *args, **options):
        for code, name in [("mtn", "MTN"), ("telecel", "Telecel"), ("airteltigo", "AirtelTigo")]:
            network, _ = Network.objects.get_or_create(code=code, defaults={"name": name})
            for gb in (1, 2, 5, 10):
                Bundle.objects.get_or_create(
                    network=network, data_mb=gb * 1024, validity="Non-expiry",
                    defaults={"price": gb * 6, "is_active": False})
        self.stdout.write("Seeded. Bundles are inactive with placeholder prices.")
