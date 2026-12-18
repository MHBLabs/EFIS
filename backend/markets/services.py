import gzip
import logging
from contextlib import contextmanager
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.cache import cache
from django.db import connection, transaction
from django.utils import timezone

from .models import Attempt, Collection, Instrument, Price, Source, SnapshotFile
from .providers import PROVIDER, MarketProvider, ProviderError, TemporaryError

log = logging.getLogger("markets")


class Busy(Exception):
    pass


class Throttled(Busy):
    pass


@contextmanager
def locked(code):
    key = "efis.collect." + code
    if connection.vendor == "postgresql":
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_try_advisory_lock(hashtext(%s))", [key])
            if not cursor.fetchone()[0]:
                raise Busy
            try:
                yield
            finally:
                cursor.execute("SELECT pg_advisory_unlock(hashtext(%s))", [key])
    else:
        if not cache.add(key, True, timeout=300):
            raise Busy
        try:
            yield
        finally:
            cache.delete(key)


def collect(provider: MarketProvider = PROVIDER, trigger="cli"):
    with locked(provider.code):
        source = Source.objects.get(pk=provider.code)
        now = timezone.now()
        if not source.active:
            raise ProviderError("Inactive provider")
        if source.next_allowed and source.next_allowed > now:
            raise Throttled
        # No other writer can own this provider while its advisory lock is held.
        Attempt.objects.filter(provider=source, status="running",
                               started__lt=now - timedelta(minutes=5)).update(
                                   status="interrupted", finished=now)
        attempt = Attempt.objects.create(provider=source, trigger=trigger)
        try:
            instruments = {i.symbol: i for i in Instrument.objects.filter(active=True)
                           if provider.supports(i)}
            if not instruments:
                raise ProviderError("No matching instruments.")
            if source.pk == "paprika" and trigger == "scheduled" and source.success:
                days = min(180, max(7, (now - source.success).days + 3))
                snapshot = provider.fetch(set(instruments), days=days)
            else:
                snapshot = provider.fetch(set(instruments))
            if set(instruments) != {key[0] for key in snapshot.quotes}:
                raise ProviderError("Incomplete coverage")
            with transaction.atomic():
                batch = persist(source, instruments, snapshot)
                source.success = batch.retrieved_at
                source.error = ""
                attempt.batch = batch
                attempt.status = "success"
                finish(attempt, source)
            return batch
        except Exception as exc:
            source.refresh_from_db()
            source.failure = timezone.now()
            source.error = (str(exc)[:40] if isinstance(exc, ProviderError)
                            else "Storage error")
            attempt.batch = None
            attempt.status = "temporary" if isinstance(exc, TemporaryError) else "failed"
            finish(attempt, source, getattr(exc, "wait", 0))
            log.warning("collection.failed", extra={"context": {
                "provider": source.pk, "reason": source.error}})
            raise


def finish(attempt, source, wait=0):
    attempt.finished = timezone.now()
    seconds = max(source.metadata["minimum_interval_seconds"], wait)
    if seconds > 365 * 86400:
        source.active = False
        source.save(update_fields=["active"])
        seconds = 365 * 86400
    source.next_allowed = attempt.finished + timedelta(seconds=seconds)
    source.save(update_fields=["success", "failure", "error", "next_allowed"])
    attempt.save()


def persist(source, instruments, snapshot):
    now = timezone.now()
    if snapshot.payload and settings.RETAIN_SNAPSHOTS:
        SnapshotFile.objects.get_or_create(sha256=snapshot.sha256,
            defaults={"compressed": lambda: gzip.compress(snapshot.payload, mtime=0)})
    batch = Collection.objects.create(source=source.name, provider=source,
        ingested_at=now, retrieved_at=snapshot.retrieved_at, sha256=snapshot.sha256,
        missing=snapshot.missing, details={"duplicates": snapshot.duplicates})
    rows = Price.objects.filter(instrument__in=instruments.values(), provider=source, current=True)
    existing = {(row.instrument_id, row.source_date): row for row in rows}
    # Preserve provenance when enriching a legacy row from the exact same bytes.
    identical = set(Collection.objects.filter(provider=source, sha256=snapshot.sha256)
                    .values_list("pk", flat=True))
    enriched = []
    previous = {}
    inserts, replaced = [], []
    for key, price in sorted(snapshot.quotes.items()):
        symbol, day = key
        instrument = instruments[symbol]
        old = existing.get((instrument.pk, day))
        prior = previous.get(symbol)
        previous[symbol] = (day, price)
        raw = snapshot.original.get(key, "")
        stamp = snapshot.timestamps.get(key)
        if old:
            if (old.price == price and old.source_timestamp == stamp and
                    (not old.raw_value or Decimal(old.raw_value) == Decimal(raw or price))):
                if not old.raw_value and raw and old.collection_id in identical:
                    old.raw_value = raw
                    enriched.append(old)
                continue
            replaced.append(old.pk)
        flags = []
        if prior:
            gap = (day - prior[0]).days
            crypto = instrument.asset_class == "crypto"
            if gap > (1 if crypto else 4):
                flags.append("calendar_gap")
            if abs(price / prior[1] - 1) > Decimal("0.30" if crypto else "0.05"):
                flags.append("large_move")
        inserts.append(Price(instrument=instrument, source_date=day, provider=source,
            collection=batch, price=price, raw_value=raw, source_timestamp=stamp,
            flags=flags, quality="suspicious" if "large_move" in flags else "validated"))
    if enriched:
        Price.objects.bulk_update(enriched, ["raw_value"], batch_size=500)
    Price.objects.filter(pk__in=replaced).update(current=False, superseded_at=now)
    Price.objects.bulk_create(inserts, batch_size=500)
    batch.inserted = len(inserts)
    batch.details.update(revisions=len(replaced), flagged=sum(bool(p.flags) for p in inserts))
    batch.save(update_fields=["inserted", "details"])
    log.info("collection.saved", extra={"context": {
        "source": source.pk, "new": batch.inserted, **batch.details}})
    return batch
