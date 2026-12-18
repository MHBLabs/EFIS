"""Daily H.10 reference observations, quoted by the mirror in local units per USD."""
import csv
import hashlib
import io
import json
import time
from dataclasses import dataclass, field
from datetime import UTC
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError
from xml.etree import ElementTree as ET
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
    original: dict = field(default_factory=dict)
    timestamps: dict = field(default_factory=dict)
    payload: bytes = b""
    duplicates: int = 0


class TemporaryError(ProviderError):
    def __init__(self, category, wait=0):
        super().__init__(category)
        self.wait = wait


def download(url, limit=2**20):
    for attempt in range(3):
        wait = 2 ** attempt
        try:
            with urlopen(url, timeout=20) as response:
                raw = response.read(limit + 1)
                if len(raw) > limit:
                    raise ProviderError("Oversized payload")
                return raw
        except HTTPError as exc:
            if exc.code not in (408, 429, 500, 502, 503, 504):
                raise ProviderError(f"HTTP {exc.code}") from exc
            reason = f"HTTP {exc.code}"
            retry = exc.headers.get("Retry-After")
            if retry:
                try:
                    seconds = int(retry) if retry.isdigit() else (
                        parsedate_to_datetime(retry) - timezone.now()).total_seconds()
                    wait = max(wait, int(seconds) + 1)
                except (ValueError, TypeError, OverflowError):
                    pass
        except (OSError, HTTPException):
            reason = "Network error"
        if wait > 4 or attempt == 2:
            raise TemporaryError(reason, wait)
        time.sleep(wait)


class MarketProvider(Protocol):
    code: str
    name: str
    url: str

    def supports(self, instrument: Instrument) -> bool: ...
    def fetch(self, symbols: set[str]) -> Snapshot: ...


class H10Provider:
    code = "h10"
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
        raw = download(self.url, self.limit)
        return self.parse(raw, symbols, timezone.now())

    def parse(self, raw, symbols, retrieved):
        if len(raw) > self.limit:
            raise ProviderError("Snapshot too large.")
        today = retrieved.date()
        start = today - timedelta(days=3 * 366)
        quotes = {}
        missing = duplicates = 0
        original = {}
        previous = {}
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
                if symbol in previous and observed < previous[symbol]:
                    raise ProviderError("Unordered H.10 observations")
                previous[symbol] = observed
                if not text.strip():
                    missing += 1
                    continue
                rate = Decimal(text)
                if not rate.is_finite() or not Decimal("1e-8") <= rate <= Decimal("1e8"):
                    raise ProviderError("Invalid FX reference rate.")
                if len(text) > 80:
                    raise ProviderError("Oversized decimal")
                price = rate if symbol.startswith("USD") else 1 / rate
                price = price.quantize(Decimal("0.0000000001"))
                key = (symbol, observed)
                if key in quotes:
                    duplicates += 1
                    if Decimal(original[key]) != rate:
                        raise ProviderError("Conflicting duplicate.")
                original[key] = text
                if quotes.setdefault((symbol, observed), price) != price:
                    raise ProviderError("Conflicting duplicate.")
        except (csv.Error, ValueError, DecimalException) as exc:
            raise ProviderError("Malformed H.10 file.") from exc
        if {s for s, _ in quotes} != symbols:
            raise ProviderError("Incomplete instrument coverage.")
        return Snapshot(quotes, retrieved, hashlib.sha256(raw).hexdigest(), missing, original, {}, raw, duplicates)


PROVIDER: MarketProvider = H10Provider()


class ECBProvider:
    code = "ecb"
    name = "European Central Bank"
    url = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist-90d.xml"

    def supports(self, instrument):
        return instrument.symbol == "EURUSD" and PROVIDER.supports(instrument)

    def fetch(self, symbols):
        return self.parse(download(self.url), symbols, timezone.now())

    def parse(self, raw, symbols, retrieved):
        quotes, original = {}, {}
        missing = duplicates = 0
        try:
            if b"<!DOCTYPE" in raw:
                raise ProviderError("Unexpected XML type")
            root = ET.fromstring(raw)
            ns = "{http://www.ecb.int/vocabulary/2002-08-01/eurofxref}"
            previous = retrieved.date()
            for group in root.iter(ns + "Cube"):
                if "time" not in group.attrib:
                    continue
                day = date.fromisoformat(group.attrib["time"])
                if day > previous:
                    raise ProviderError("Future or unordered ECB data")
                previous = day
                values = group.findall(ns + "Cube[@currency='USD']")
                missing += int(not values)
                for entry in values:
                    key = ("EURUSD", day)
                    number = entry.attrib["rate"]
                    duplicates += key in quotes
                    add_rate(quotes, original, key, number)
        except (KeyError, ValueError, ET.ParseError, DecimalException) as exc:
            raise ProviderError("Malformed ECB snapshot") from exc
        if not quotes or symbols != {"EURUSD"}:
            raise ProviderError("Missing ECB series")
        return Snapshot(quotes, retrieved, hashlib.sha256(raw).hexdigest(), missing,
                        original, duplicates=duplicates)


def add_rate(quotes, original, key, value):
    if len(str(value)) > 80:
        raise ProviderError("Oversized decimal")
    number = Decimal(str(value))
    if not number.is_finite() or not Decimal("1e-10") <= number < Decimal("1e16"):
        raise ProviderError("Invalid price")
    if key in original and Decimal(original[key]) != number:
        raise ProviderError("Conflicting duplicate")
    original[key] = str(value)
    quotes[key] = number.quantize(Decimal("0.0000000001"))


class PaprikaProvider:
    code = "paprika"
    name = "CoinPaprika"
    url = "https://coinpaprika.com/"
    series = {"BTCUSD": "btc-bitcoin", "ETHUSD": "eth-ethereum"}

    def supports(self, i):
        return (i.symbol in self.series and i.base_currency == i.symbol[:3]
                and i.quote_currency == "USD" and i.unit == "USD per " + i.base_currency
                and i.asset_class == "crypto" and i.market == "reference"
                and i.contract == "spot" and i.venue == "Aggregate")

    def fetch(self, symbols, days=180):
        start = timezone.localdate() - timedelta(days=days)
        payloads = {}
        for symbol in sorted(symbols):
            slug = self.series[symbol]
            payloads[symbol] = download(
                f"https://api.coinpaprika.com/v1/tickers/{slug}/historical"
                f"?start={start}&interval=1d&quote=usd")
        return self.parse(payloads, timezone.now())

    def parse(self, payloads, retrieved):
        digest = hashlib.sha256()
        quotes, original, stamps = {}, {}, {}
        missing = duplicates = 0
        try:
            for symbol, raw in sorted(payloads.items()):
                digest.update(symbol.encode() + hashlib.sha256(raw).digest())
                rows = json.loads(raw, parse_float=Decimal)
                if not isinstance(rows, list) or not rows:
                    raise ProviderError("Missing daily series")
                previous = None
                for row in rows:
                    stamp = datetime.fromisoformat(row["timestamp"])
                    if stamp.tzinfo is None or stamp > retrieved or (previous and stamp < previous):
                        raise ProviderError("Invalid ticker time")
                    stamp = stamp.astimezone(UTC)
                    previous = stamp
                    if stamp.date() == retrieved.date() or row["price"] is None:
                        missing += row["price"] is None
                        continue
                    key = (symbol, stamp.date())
                    if key in stamps and stamps[key] != stamp:
                        raise ProviderError("Unexpected intraday series")
                    duplicates += key in quotes
                    add_rate(quotes, original, key, row["price"])
                    stamps[key] = stamp
                if not any(k[0] == symbol for k in quotes):
                    raise ProviderError("No complete ticker days")
        except (ValueError, KeyError, TypeError, DecimalException) as exc:
            raise ProviderError("Malformed ticker data") from exc
        return Snapshot(quotes, retrieved, digest.hexdigest(), missing, original,
                        stamps, duplicates=duplicates)


PROVIDERS = {p.code: p for p in (PROVIDER, ECBProvider(), PaprikaProvider())}
