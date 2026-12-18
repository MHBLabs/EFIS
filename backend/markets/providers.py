"""Daily H.10 reference observations, quoted by the mirror in local units per USD."""
import csv
import hashlib
import io
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal, DecimalException
from http.client import HTTPException
from typing import Protocol
from urllib.request import urlopen

from django.utils import timezone

from .models import Instrument


class ProviderError(Exception):
    """The provider failed to supply a usable snapshot."""


@dataclass(frozen=True)
class Snapshot:
    quotes: dict[tuple[str, date], Decimal]
    retrieved_at: datetime
    sha256: str
    missing: int


class MarketProvider(Protocol):
    name: str
    url: str

    def supports(self, instrument: Instrument) -> bool: ...
    def fetch(self, symbols: set[str]) -> Snapshot: ...


class H10Provider:
    name = "Federal Reserve H.10"
    url = "https://raw.githubusercontent.com/datasets/exchange-rates/main/data/daily.csv"
    series = {
        "Euro": "EURUSD", "United Kingdom": "GBPUSD", "Japan": "USDJPY",
        "Canada": "USDCAD", "Australia": "AUDUSD", "Switzerland": "USDCHF",
        "New Zealand": "NZDUSD", "China": "USDCNY", "India": "USDINR", "Mexico": "USDMXN",
    }
    limit = 16 * 1024 * 1024

    def supports(self, instrument):
        i = instrument
        return (i.symbol in self.series.values() and i.asset_class == "fx"
                and i.market == "reference" and i.contract == "spot" and i.venue == "H.10"
                and i.base_currency == i.symbol[:3] and i.quote_currency == i.symbol[3:]
                and i.unit == f"{i.quote_currency} per {i.base_currency}")

    def fetch(self, symbols):
        try:
            with urlopen(self.url, timeout=20) as response:
                raw = response.read(self.limit + 1)
        except (OSError, HTTPException) as exc:
            raise ProviderError("Could not retrieve H.10 data.") from exc
        return self.parse(raw, symbols, timezone.now())

    def parse(self, raw, symbols, retrieved):
        if len(raw) > self.limit:
            raise ProviderError("Snapshot too large.")
        today = retrieved.date()
        start = today - timedelta(days=3 * 366)
        quotes = {}
        missing = 0
        try:
            rows = csv.reader(io.StringIO(raw.decode("utf-8-sig")), strict=True)
            if next(rows, []) != ["Date", "Country", "Exchange rate"]:
                raise ProviderError("Unexpected H.10 columns.")
            for day, country, text in rows:
                symbol = self.series.get(country)
                if symbol not in symbols:
                    continue
                observed = date.fromisoformat(day)
                if observed < start:
                    continue
                if observed > today:
                    raise ProviderError("Future observation.")
                if not text.strip():
                    missing += 1
                    continue
                rate = Decimal(text)
                if not rate.is_finite() or not Decimal("1e-8") <= rate <= Decimal("1e8"):
                    raise ProviderError("Invalid FX reference rate.")
                price = rate if symbol.startswith("USD") else 1 / rate
                price = price.quantize(Decimal("0.0000000001"))
                if quotes.setdefault((symbol, observed), price) != price:
                    raise ProviderError("Conflicting duplicate.")
        except (csv.Error, ValueError, DecimalException) as exc:
            raise ProviderError("Malformed H.10 file.") from exc
        if {s for s, _ in quotes} != symbols:
            raise ProviderError("Incomplete instrument coverage.")
        return Snapshot(quotes, retrieved, hashlib.sha256(raw).hexdigest(), missing)


PROVIDER: MarketProvider = H10Provider()
