from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import patch

from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db import DatabaseError, IntegrityError, transaction
from django.test import Client, TestCase

from .models import Collection, Instrument, Price, Source
from .providers import PROVIDER, ProviderError
from .services import collect


# Synthetic values, isolated to the test database.
NOW = datetime(2026, 1, 5, tzinfo=timezone.utc)
HEADER = b"Date,Country,Exchange rate\n"
CSV = HEADER + (b"2026-01-01,Euro,0.8\n2026-01-02,Euro,\n"
                b"2026-01-03,Euro,1\n2026-01-03,Euro,1\n2026-01-03,Japan,120")


class MarketTests(TestCase):
    def setUp(self):
        cache.clear()
        Instrument.objects.exclude(symbol__in=["EURUSD", "USDJPY"]).update(active=False)

    def load(self, raw=CSV):
        Source.objects.filter(pk="h10").update(next_allowed=None)
        snapshot = PROVIDER.parse(raw, {"EURUSD", "USDJPY"}, NOW)
        with patch.object(PROVIDER, "fetch", return_value=snapshot):
            return collect()

    def test_normalization_and_missing(self):
        batch = self.load()
        self.assertEqual((batch.inserted, batch.missing), (3, 1))
        self.assertEqual(Price.objects.get(instrument__symbol="USDJPY").price, 120)
        earliest = Price.objects.earliest("source_date")
        self.assertEqual(earliest.price, Decimal("1.25"))
        self.assertIsNone(earliest.source_timestamp)
        self.assertIsNone(earliest.bid)

    def test_duplicate_revision_and_reversal(self):
        self.load()
        Price.objects.update(raw_value="")
        self.assertEqual(self.load().inserted, 0)
        self.assertFalse(Price.objects.filter(raw_value="").exists())
        self.assertEqual(self.load(CSV.replace(b"0.8", b"0.9")).inserted, 1)
        self.assertEqual(self.load().inserted, 1)
        self.assertEqual(Price.objects.filter(current=True).count(), 3)
        self.assertEqual(Price.objects.filter(current=False).count(), 2)

    def test_bad_snapshot(self):
        for raw in [b"", HEADER, HEADER + b"bad", HEADER + b"2026-01-01,Euro,1,2",
                    HEADER + b"2026-01-06,Euro,1", CSV + b"\n2026-01-03,Euro,2", CSV + b"\n2026-01-01,Euro,0.8",
                    HEADER + b"2026-01-01,Euro,0", HEADER + b"2026-01-01,Euro,-1",
                    HEADER + b"2026-01-01,Euro,NaN", HEADER + b"2026-01-01,Euro,inf"]:
            with self.subTest(raw=raw), self.assertRaises(ProviderError):
                PROVIDER.parse(raw, {"EURUSD"}, NOW)

    def test_database_guards_and_atomicity(self):
        self.load()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Price.objects.update(bid=2, ask=1)
        with patch.object(Price.objects, "bulk_create", side_effect=DatabaseError):
            with self.assertRaises(DatabaseError):
                self.load(CSV.replace(b"0.8", b"0.9"))
        self.assertEqual(Price.objects.filter(current=True).count(), 3)
        self.assertEqual(Collection.objects.count(), 1)

    def test_incompatible_contract_and_market(self):
        item = Instrument.objects.get(symbol="EURUSD")
        item.market = "official"
        self.assertFalse(PROVIDER.supports(item))
        item.contract = "future"
        with self.assertRaises(ValidationError):
            item.full_clean()

    def test_api(self):
        self.assertEqual(self.client.get("/api/health/").status_code, 200)
        self.assertIsNone(self.client.get("/api/overview/").json()["source"]["retrieved_at"])
        self.load()
        row = self.client.get("/api/overview/").json()["instruments"][0]
        self.assertEqual(row["change"], -20)
        url = "/api/instruments/EURUSD/history/"
        self.assertEqual(self.client.get(url + "?start=bad").status_code, 400)
        self.assertEqual(self.client.get(url + "?start=2026-01-04&end=2026-01-01").status_code, 400)
        self.assertEqual(len(self.client.get(url + "?end=2026-01-02").json()["prices"]), 1)
        self.assertEqual(self.client.get("/api/instruments/X/history/").status_code, 404)

    def test_refresh_csrf_success_and_throttle(self):
        client = Client(enforce_csrf_checks=True)
        url = "/api/refresh/"
        self.assertEqual(client.post(url).status_code, 403)
        client.get("/api/overview/")
        headers = {"HTTP_X_CSRFTOKEN": client.cookies["csrftoken"].value}
        with patch.object(PROVIDER, "fetch", return_value=PROVIDER.parse(
                CSV, {"EURUSD", "USDJPY"}, NOW)):
            self.assertEqual(client.post(url, **headers).json()["inserted"], 3)
            self.assertEqual(client.post(url, **headers).status_code, 429)

    @patch("markets.providers.time.sleep", new=lambda _: None)
    @patch("markets.providers.urlopen", side_effect=TimeoutError)
    def test_failed_refresh_retains_data(self, _):
        self.load()
        Source.objects.filter(pk="h10").update(next_allowed=None)
        self.assertEqual(self.client.post("/api/refresh/").status_code, 502)
        self.assertEqual(Price.objects.count(), 3)

    def test_staff_management_and_distinct_iranian_rates(self):
        from django.contrib.auth import get_user_model

        url = "/admin/markets/instrument/add/"
        self.assertEqual(self.client.get(url).status_code, 302)
        admin = get_user_model().objects.create_superuser(username="operator")
        self.client.force_login(admin)
        for quote, market in (("IRT", "free"), ("IRR", "official")):
            symbol = f"USD{quote}_{market.upper()}"
            response = self.client.post(url, {
                "symbol": symbol, "name": symbol, "asset_class": "fx",
                "base_currency": "USD", "quote_currency": quote,
                "unit": f"{quote} per USD", "venue": "Unmapped",
                "contract": "spot", "market": market, "rank": 20, "active": "on",
            })
            self.assertEqual(response.status_code, 302)
            self.assertFalse(PROVIDER.supports(Instrument.objects.get(symbol=symbol)))
        self.assertEqual(Price.objects.count(), 0)

    def test_no_silent_partial_coverage(self):
        with self.assertRaises(ProviderError):
            PROVIDER.parse(HEADER + b"2026-01-03,Japan,120",
                           {"USDJPY", "EURUSD"}, NOW)
        self.assertEqual(Collection.objects.count(), 0)

    def test_portable_fixture_microseconds(self):
        from django.core import serializers

        batch = self.load()
        batch.retrieved_at = NOW.replace(microsecond=123456)
        data = serializers.serialize("precise", [batch])
        self.assertEqual(next(serializers.deserialize("precise", data)).object.retrieved_at,
                         batch.retrieved_at)

    def test_current_quote_uniqueness(self):
        self.load()
        row = Price.objects.first()
        row.pk = None
        with self.assertRaises(IntegrityError), transaction.atomic():
            row.save()
