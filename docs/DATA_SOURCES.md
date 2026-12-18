# Data sources · 2026-12-18
These integrations are for private local research only. Recheck terms before any redistribution or commercial use. Public source code contains no market archives.

| ID | Input and coverage | Processing |
|---|---|---|
|h10|[Federal Reserve H.10](https://www.federalreserve.gov/releases/h10/) via FRED and [PDDL mirror](https://github.com/datasets/exchange-rates), weekly, 1,098-day lookback|Ten daily reference pairs, reciprocal EUR, GBP, AUD, NZD. Credit the Board, FRED and archive. Preserve compressed bytes by default.|
|ecb|[European Central Bank reference rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html), 90-day XML, working days|Direct USD per EUR. [ECB terms](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html). No raw XML retained. Frankfurter is not counted as separate evidence.|
|paprika|[CoinPaprika historical USD tickers](https://coinpaprika.com/education/free-crypto-historical-data-api), personal tier, 20,000 calls per month|BTC and ETH, 180 completed UTC days on manual import. Scheduled rolling window of 7 to 180 days. Aggregates, not trade prints. No raw JSON retained. Respect personal use and attribution.|

Verified all three from Docker. CoinGecko responded to a public BTC probe but was not added. Kraken, Coin Metrics and Bitstamp returned 403. Coinbase TLS negotiation failed. No alternative access attempted to blocked services.

## Iran · investigation only
[Navasan documentation](https://www.navasan.tech/en/api) responded 200. Its [catalog](https://www.navasan.tech/module.php) lists USD, EUR, GBP, OMR, AED, gold and coins. Confirm contract, API key, history, quote unit and storage rights first. Do not infer free-market IRT from an unspecified rial series. Preserve original units and use an explicit factor of ten only for confirmed conventional rial/toman conversions. Keep free cash, official USD/IRR and remittance series distinct. [CBI](https://www.cbi.ir/) homepage responded 200 without establishing a licensed history feed. [Exchange center](https://www.ice.ir/) failed certificate validation. [TSETMC](https://www.tsetmc.com/) returned 403. No securities API entitlement established.
Require a documented venue calendar and opening hours in Asia/Tehran, separate buy/sell, bullion purity and weight (e.g. 18k per gram vs mithqal), coin issue and denomination (Emami, Bahar, half, quarter), original Solar Hijri dates alongside tested Gregorian conversions, equity identifier and corporate action policy. No automated Iranian collection enabled.
