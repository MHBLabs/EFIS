from django.core.management.base import BaseCommand, CommandError

from markets.providers import PROVIDERS, ProviderError
from markets.services import Busy, collect


class Command(BaseCommand):
    help = "Refresh a registered daily provider, default H.10."

    def add_arguments(self, parser):
        parser.add_argument("--provider", choices=[*PROVIDERS, "all"], default="h10")

    def handle(self, *args, provider, **options):
        failed = []
        for code in PROVIDERS if provider == "all" else [provider]:
            try:
                result = collect(PROVIDERS[code], trigger="cli")
                self.stdout.write(f"{code}: {result.inserted} new, {result.missing} missing")
            except (ProviderError, Busy) as exc:
                failed.append(f"{code}: {str(exc) or 'busy or throttled'}")
        if failed:
            raise CommandError(", ".join(failed))
