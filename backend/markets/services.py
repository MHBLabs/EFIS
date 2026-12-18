import logging

from django.core.cache import cache
from django.db import transaction

from .models import Collection, Instrument, Price
from .providers import PROVIDER, MarketProvider, ProviderError

log = logging.getLogger("markets")


class Busy(Exception):
    pass


def collect(provider: MarketProvider = PROVIDER):
    # Local single-process guard. Use a shared lock before scaling writers.
    if not cache.add("collecting", True, timeout=120):
        raise Busy
    try:
        instruments = {i.symbol: i for i in Instrument.objects.filter(active=True)
                       if provider.supports(i)}
        if not instruments:
            raise ProviderError("No matching instruments.")
        snapshot = provider.fetch(set(instruments))
        with transaction.atomic():
            batch = Collection.objects.create(source=provider.name,
                                               retrieved_at=snapshot.retrieved_at,
                                               sha256=snapshot.sha256, missing=snapshot.missing)
            rows = Price.objects.filter(instrument__in=instruments.values(), current=True)
            existing = {(s, day): (pk, value) for s, day, pk, value in rows.values_list(
                "instrument__symbol", "source_date", "pk", "price")}
            inserts, replaced = [], []
            for key, price in snapshot.quotes.items():
                if key in existing:
                    pk, previous = existing[key]
                    if previous == price:
                        continue
                    replaced.append(pk)
                symbol, observed = key
                inserts.append(Price(instrument=instruments[symbol], source_date=observed,
                                     collection=batch, price=price))
            Price.objects.filter(pk__in=replaced).update(current=False)
            Price.objects.bulk_create(inserts)
            batch.inserted = len(inserts)
            batch.save(update_fields=["inserted"])
        log.info("collection.completed", extra={"context": {
            "source": batch.source, "new": batch.inserted, "missing": batch.missing,
            "revised": len(replaced), "sha256": batch.sha256}})
        return batch
    except ProviderError as exc:
        log.warning("collection.failed", extra={"context": {"reason": str(exc)}})
        raise
    finally:
        cache.delete("collecting")
