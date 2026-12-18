"""Read-only verification of the full market registry, batches and observations."""
import hashlib
import json

from django.core.management.base import BaseCommand
from django.db.models import Max, Min

from markets.models import Collection, Instrument, Price


class Command(BaseCommand):
    help = "Print deterministic checksums and coverage for backup comparisons."

    def handle(self, **options):
        for model in (Instrument, Collection, Price):
            digest = hashlib.sha256()
            count = 0
            for row in model.objects.order_by("pk").values().iterator():
                digest.update(json.dumps(row, default=str, sort_keys=True).encode() + b"\n")
                count += 1
            self.stdout.write(f"{model.__name__} {count} {digest.hexdigest()}")
        current = Price.objects.filter(current=True)
        self.stdout.write(str(current.aggregate(first=Min("source_date"), last=Max("source_date"))))
        self.stdout.write(f"Superseded: {Price.objects.filter(current=False).count()}")
        latest = Collection.objects.order_by("-retrieved_at").first()
        if latest:
            self.stdout.write(f"Retrieved: {latest.retrieved_at}, missing: {latest.missing}")
