"""Read-only verification of the full market registry, batches and observations."""
import gzip
import hashlib
import json

from django.core.management.base import BaseCommand
from django.db.models import Max, Min

from markets.models import Attempt, Collection, Instrument, Price, SnapshotFile, Source


class Command(BaseCommand):
    help = "Print deterministic checksums and coverage for backup comparisons."

    def handle(self, **options):
        for model in (Instrument, Collection, Price, Source, Attempt, SnapshotFile):
            digest = hashlib.sha256()
            count = 0
            for row in model.objects.order_by("pk").values().iterator():
                if model is SnapshotFile:
                    content = gzip.decompress(row.pop("compressed"))
                    if hashlib.sha256(content).hexdigest() != row["sha256"]:
                        raise ValueError("Invalid snapshot checksum")
                digest.update(json.dumps(row, default=str, sort_keys=True).encode() + b"\n")
                count += 1
            self.stdout.write(f"{model.__name__} {count} {digest.hexdigest()}")
        current = Price.objects.filter(current=True)
        for group in current.values("provider_id").annotate(
                first=Min("source_date"), last=Max("source_date")).order_by("provider_id"):
            self.stdout.write(str(group))
        self.stdout.write(str(current.aggregate(first=Min("source_date"), last=Max("source_date"))))
        self.stdout.write(f"Superseded: {Price.objects.filter(current=False).count()}")
        latest = Collection.objects.order_by("-retrieved_at").first()
        if latest:
            self.stdout.write(f"Retrieved: {latest.retrieved_at}, missing: {latest.missing}")
