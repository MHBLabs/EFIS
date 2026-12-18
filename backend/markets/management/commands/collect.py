from django.core.management.base import BaseCommand, CommandError

from markets.providers import ProviderError
from markets.services import Busy, collect


class Command(BaseCommand):
    help = "Refresh daily H.10 FX observations."

    def handle(self, *args, **options):
        try:
            result = collect()
        except (ProviderError, Busy) as exc:
            raise CommandError(str(exc) or "Collection in progress.") from exc
        self.stdout.write(f"{result.inserted} new observations. {result.missing} blanks skipped.")
