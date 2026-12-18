"""Synthetic fixtures only. No external traffic."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import patch
from urllib.error import HTTPError

from django.db import connection, connections
from django.test import TestCase

from .models import Attempt, Instrument, Price, Source
from .providers import PROVIDERS, ProviderError, TemporaryError, download
from .services import Busy, Throttled, collect, locked
from .tasks import refresh

NOW = datetime(2026, 1, 5, tzinfo=timezone.utc)
ECB = PROVIDERS["ecb"]
XML = b"""<Cube xmlns="http://www.ecb.int/vocabulary/2002-08-01/eurofxref">
<Cube time="2026-01-03"><Cube currency="USD" rate="1.25"/></Cube>
<Cube time="2026-01-02"><Cube currency="USD" rate="1"/></Cube></Cube>"""


class SourceTests(TestCase):
    def ingest(self):
        with patch.object(ECB, "fetch", return_value=ECB.parse(XML, {"EURUSD"}, NOW)):
            return collect(ECB)

    def test_overlap_preserves_both_sources(self):
        self.ingest()
        Instrument.objects.exclude(symbol="EURUSD").update(active=False)
        h10 = PROVIDERS["h10"]
        data = h10.parse(b"Date,Country,Exchange rate\n2026-01-03,Euro,1", {"EURUSD"}, NOW)
        with patch.object(h10, "fetch", return_value=data):
            collect(h10)
        result = self.client.get("/api/v1/instruments/EURUSD/comparison/").json()
        self.assertFalse(result["eligible"])
        self.assertEqual(Decimal(result["percent_of_h10"]), 25)
        self.assertIsNone(result["time_difference"])
        self.assertEqual(Price.objects.filter(current=True).count(), 3)
        url = "/api/instruments/EURUSD/history/"
        self.assertEqual(len(self.client.get(url).json()["prices"]), 1)
        self.assertEqual(len(self.client.get(url+"?provider=ecb").json()["prices"]), 2)
        self.assertEqual(self.client.get(url+"?provider=other").status_code, 400)

    def test_jump_preserved_and_stale(self):
        self.ingest()
        self.assertEqual(Price.objects.latest("source_date").quality, "suspicious")
        self.assertEqual(self.client.get("/api/v1/data-quality/?provider=ecb")
                         .json()["results"][0]["status"], "stale")
        self.assertEqual(Attempt.objects.get().status, "success")
        with self.assertRaises(Throttled):
            collect(ECB)

    def test_bad_xml(self):
        for raw in [b"", b"<Cube/>", XML.replace(b"1.25", b"-1"),
                    XML.replace(b"2026-01-03", b"2026-01-08")]:
            with self.assertRaises(ProviderError):
                ECB.parse(raw, {"EURUSD"}, NOW)

    def test_daily_ticker(self):
        raw = b'[{"timestamp":"2026-01-03T00:00:00Z","price":3.15}]'
        provider = PROVIDERS["paprika"]
        data = provider.parse({"ETHUSD": raw}, NOW)
        self.assertEqual(next(iter(data.quotes.values())), Decimal("3.15"))
        self.assertEqual(next(iter(data.timestamps.values())).utcoffset().total_seconds(), 0)
        for bad in (b"[]", raw.replace(b"Z", b""), raw.replace(b"3.15", b"null"),
                    raw.replace(b"2026", b"2027")):
            with self.assertRaises(ProviderError):
                provider.parse({"ETHUSD": bad}, NOW)

    @patch("markets.providers.time.sleep")
    @patch("markets.providers.urlopen", side_effect=TimeoutError)
    def test_bounded_retry(self, fetch, sleep):
        with self.assertRaises(TemporaryError):
            collect(ECB)
        self.assertEqual(fetch.call_count, 3)
        self.assertEqual(sleep.call_count, 2)
        self.assertEqual(Attempt.objects.get().status, "temporary")
        self.assertTrue(Source.objects.get(pk="ecb").failure)
        self.assertFalse(Price.objects.exists())

    def test_retry_after(self):
        error = HTTPError(ECB.url, 429, "", {"Retry-After": "100"}, None)
        with patch("markets.providers.urlopen", side_effect=error) as fetch:
            with self.assertRaises(TemporaryError) as caught:
                download(ECB.url)
            self.assertGreaterEqual(caught.exception.wait, 100)
            fetch.assert_called_once()

    @patch("markets.tasks.collect", side_effect=TemporaryError("timeout", 120))
    def test_task_retry(self, _):
        with patch.object(refresh, "retry", side_effect=RuntimeError) as retry:
            with self.assertRaises(RuntimeError):
                refresh.run("ecb")
            self.assertEqual(retry.call_args.kwargs["countdown"], 120)

    def test_concurrent_guard(self):
        def contender():
            try:
                with locked("ecb"):
                    return False
            except Busy:
                return True
            finally:
                connections.close_all()

        with locked("ecb"), ThreadPoolExecutor(1) as pool:
            self.assertTrue(pool.submit(contender).result(timeout=5))
        with locked("ecb"):
            self.assertTrue(connection.vendor in {"postgresql", "sqlite"})
