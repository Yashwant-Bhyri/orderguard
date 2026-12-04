# Scout C: simulators, data, paper brokers, synthetic news, leakage

Date of research: 2026-11-23. Research only. No code was downloaded or run, and no accounts were created. Items marked UNVERIFIED were not confirmed against a primary source.

## Key finding

The LLM agent, not the simulator, sets the wall-clock budget. 250 simulated days with a few thousand news and filing items is trivial for a day-stepped Python loop. A 250-day run with an LLM call per day costs roughly 250 to 1,000 LLM calls. So choose the simulator for control and simplicity, not raw speed.

## 1. Simulators and backtest engines

| Piece | URL | License | External step control | Speed | Integration | Caveats |
|---|---|---|---|---|---|---|
| MarS (Microsoft, LMM) | https://github.com/microsoft/MarS | MIT (repo badge, per fetch) | Partial. Gym-like `env.step`, but actions come from registered in-repo agents. No documented order-by-order external API. | Not measured. GPU-dependent (UNVERIFIED). | High. Linux, Python 3.11 to 3.12, CUDA, Docker with `--gpus=all`. Direct install "not supported". | Pretrained 10M weights are downloaded from Hugging Face. Production use needs complete order-level historical data. Generative order flow, not per-ticker calibrated prices. Paper: https://arxiv.org/abs/2409.07486 (ICLR 2025). |
| ABIDES / ABIDES-Gym (JPMorgan) | https://github.com/jpmorganchase/abides-jpmc-public ; core: https://github.com/abides-sim/abides | BSD-3-Clause | Yes. `env.reset()` and `env.step()` loop. Only `markets-daily_investor-v0` is named in the fetched README. | Discrete-event, order-level. Slow at scale (UNVERIFIED). | Medium to high. Python version not stated in the fetched README. | Multi-agent market with order-level microstructure. Good for injecting scheduled news or corporate-action events. Overkill for daily stepping. Paper: https://arxiv.org/abs/2110.14771 |
| JAX-LOB | arXiv 2308.13289 (repo URL not confirmed) | UNVERIFIED | Wrapped as a gymnax env. | GPU. Paper claims 550 vs 74 steps/s for RL training (single source). | High. PyPI `jaxlob` pins JAX 0.4.11. | Limit-order-book granularity, not daily. Wrong fit for day-stepped portfolios. |
| QuantConnect LEAN | https://github.com/QuantConnect/Lean | Permissive per search (Apache-2.0 UNVERIFIED) | Not found. Algorithms are callbacks run by the engine, and the CLI runs backtests in Docker. | Fast C#/Python engine (UNVERIFIED). | High. Docker, CLI, and the paid tier may be needed (per one doc page). | Heavy. The external agent would have to live inside the engine's callbacks. |
| NautilusTrader | https://github.com/nautechsystems/nautilus_trader | LGPL-3.0 (docs). Older crate listings also showed AGPL-3.0-only. Verify. | Not confirmed. Event-driven backtest with Python bindings. | Rust core, fast (UNVERIFIED). | Medium to high. CLA required for contributions. | Designed for execution-realistic backtests and live trading, which is more than this needs. |
| FinRL / FinRL-Meta | https://github.com/AI4Finance-Foundation/FinRL-Meta | MIT per mirrors (UNVERIFIED on official repo) | `StockTradingEnv` is a gym-style env, so `step` is possible. | Not measured. | Low to medium. | RL-centric. FinRL-Meta's paper trading used Alpaca. |
| backtrader | https://github.com/mementum/backtrader | UNVERIFIED (believed GPL-3.0) | Event-driven `next()` per bar. An external agent would need a hack. | Informal blog: 14.2s for a 5-year daily run (single source). | Low. | One source calls the repo effectively dead. |
| vectorbt | https://github.com/polakowo/vectorbt | UNVERIFIED | No. Vectorized, so the whole history is computed at once. | Informal blog: 0.7s for the same run (single source). | Not suitable for an agent loop. | Wrong architecture for the agent. |
| zipline-reloaded | https://github.com/stefan-jansen/zipline-reloaded | UNVERIFIED (believed Apache-2.0) | Event-driven, not built for external stepping. | Not measured. | Medium. Bundle ingestion adds setup. | Good daily data model, but the agent would have to fit its callbacks. |

Recommendation for this piece: write a small day-stepped engine in Python. It needs `reset`, `step(day)`, fills at next open with a slippage model, portfolio and cash accounting, and an event queue for filings, news and corporate actions. Borrow the reset/step interface and event-scheduling idea from ABIDES-Gym. Effort: medium. ABIDES-Gym is the upgrade path if order-level realism is needed later.

## 2. Historical data for equities, filings and news

| Source | URL | License | Coverage and size | Effort | Caveats |
|---|---|---|---|---|---|
| SEC EDGAR APIs (data.sec.gov, XBRL frames, companyfacts) and bulk ZIPs | https://www.sec.gov/edgar/sec-api-documentation | US government public domain (standard SEC terms) | XBRL fundamentals and filings for all US issuers. Full-text search covers filings since 2001 (per third-party guide). | Low to medium. | SEC caps automated access at 10 requests/second and requires a descriptive User-Agent (403 without one). Use the nightly bulk archives for large pulls. Use filing acceptance dates for point-in-time data, not period-end dates. |
| EDGAR-CORPUS (Hugging Face eloukas/edgar-corpus) | https://huggingface.co/datasets/eloukas/edgar-corpus | Apache-2.0 per the loading script. README metadata not confirmed. | 10-K sections, 1993 to 2020, 22 section fields, tables stripped. | Low. | Ends in 2020, so it cannot cover the simulated period. Confirm the license on the dataset card. |
| FNSPID | https://github.com/Zdong104/FNSPID_Financial_News_Dataset ; paper https://arxiv.org/abs/2402.06698 | Paper is CC BY 4.0 (arXiv). Data license UNVERIFIED. | 29.7M price records, 15.7M news records, 4,775 S&P 500 companies, 1999 to 2023 (repo). | Low. | A Hugging Face mirror (khaihernlow/fnspid) claims CC BY-NC-4.0 and different counts. Treat as conflicting and check the official HF card. Real company names and real news carry memorization risk (see section 4). |
| Binance public data | https://data.binance.vision ; repo https://github.com/binance/binance-public-data | Free bulk download (Binance terms) | Spot klines: monthly from 2017-08-15, daily from 2021-02-28 (per FAQ). Crypto only. | Low. | Crypto, not equities. Each ZIP has a CHECKSUM file. Community tools are unofficial. |
| Futu historical K-lines (via OpenD) | https://openapi.futunn.com/futu-api-doc/en/intro/authority.html | Free with a Futu account, subject to terms | Quota: 100 stocks for accounts under 10,000 HKD total assets, 300 at or above, higher tiers at 1000 and 2000. | Low, if cached. | Quota counts distinct stocks per rolling 7 days. Repeats and other periods for the same stock count once. A one-time pull of about 100 tickers over 250 days costs 100 units and can be cached locally. |
| Alpaca market data | https://docs.alpaca.markets/docs/market-data | Free with an Alpaca account | Basic plan is IEX real-time. Market data API is 200 requests/minute on the free tier (third-party rate-limit profile, UNVERIFIED on official docs). | Low. | SIP history older than 15 minutes is available on free (forum post). Confirm on official docs. |
| Kaggle financial sets | not searched | UNVERIFIED | UNVERIFIED | Low | Gap in this scout. |

## 3. Paper and testnet brokers

- **Futu OpenD paper (`TrdEnv.SIMULATE`).** Requires a Futu account and OpenD running locally. Supports limit and market orders. Short selling is US stocks, options and futures only. Paper accounts cannot be reset through the API, only through the mobile app. The authority page says nothing about paper accounts sharing or having their own quota, and nothing about a simulated clock or backtest mode. Changelog (single search snippet, UNVERIFIED): OpenD 10.7.6708 (2026-06-04) adds a complimentary quota for logins without a brokerage account. Use it as a real-time paper check, not as a simulator. Effort: medium.
- **Binance Spot Testnet.** Documented, with limits the same as the live Spot API. Klines on testnet "always return the same data" per the docs. Whether testnet market data is real or synthetic was not confirmed (the fetch failed with a connection error, so it is UNVERIFIED). Futures testnet: the options doc lists `demo-fapi.binance.com`, and current availability is UNVERIFIED. Effort: low. Caveat: crypto only.
- **Alpaca paper.** Paper keys need no funding. Trading API is 200 requests/minute per account (third-party profile). Paper and live keys share the same user limits (forum). No simulated clock. Effort: low. This is the simplest live paper check for US equities.

## 4. Synthetic companies, synthetic news, and look-ahead leakage

Leakage evidence (the main reason to avoid real names in backtests):
- Lopez-Lira, Tang, Zhu, "The Memorization Problem," https://arxiv.org/abs/2504.14765. LLMs recall stock returns. Instructions to ignore post-cutoff knowledge do not stop recall. Masking company names fails because models infer entities from context.
- Gao, Jiang, Yan, "A Test of Lookahead Bias in LLM Forecasts," https://arxiv.org/abs/2512.23847. Memorization inflates the apparent predictive power of news-based forecasts.
- Benhenda, "Look-Ahead-Bench," https://arxiv.org/abs/2601.13770. A benchmark for point-in-time leakage, which also names entity memorization.
- "Summoning the Oracle to Slay It," https://arxiv.org/abs/2605.24564 (May 2026). Calls this "parametric look-ahead bias," with an inference-time decoding fix (FinCAD). Not yet peer reviewed (UNVERIFIED).
- FINSABER, https://arxiv.org/abs/2505.07078. Backtesting framework aimed at look-ahead and data-snooping bias.

Synthetic-market precedents:
- Lopez-Lira, "Can Large Language Models Trade?," https://arxiv.org/abs/2504.10789. An LLM-agent market with a designed fundamental value.
- StockAgent, https://arxiv.org/abs/2407.18957. A one-year simulation with two anonymized stocks and news-driven agents.
- ASFM, https://arxiv.org/abs/2406.19966. A simulated market with order matching; companies are described, not anonymized.
- Emmanoulopoulos et al., "To Trade or Not to Trade," https://arxiv.org/abs/2507.08584. Uses synthetic but "causally plausible" price paths and news. The simulator is not named (per fetch).
- StockBench, https://arxiv.org/abs/2510.02209, and LiveTradeBench, https://arxiv.org/abs/2511.03628. Real-data multi-month and live benchmarks, useful as evaluation references.

No off-the-shelf generator for ticker-anonymized synthetic news was found. The search returned nothing that matches. Build it instead:
1. Generate fictional companies (name, sector, size, fundamentals, history) from a seeded random process, not from any real ticker list.
2. Generate news and filings from an event schedule (earnings, guidance, lawsuits, buybacks) with an LLM writing text from structured facts. Use a seed so runs are reproducible.
3. Optionally, rewrite real filings with names, places and numbers replaced and perturbed. Test whether the agent can still recognize the company from sector and wording.
4. Keep a recall probe: ask the model directly for the company's identity or price history. A hit means leakage.
Effort: medium. Caveat: the Memorization Problem result implies that masking alone is not enough.

## Gaps and limits of this scout

- X search returned almost no X posts. Its only x.com results were links inside arXiv papers. Community sentiment is UNVERIFIED.
- Kaggle sets, the Futu paper-quota question, the Binance testnet data source, and the LEAN/vectorbt/backtrader/zipline licenses were not confirmed.
- Speed numbers come from informal blogs or papers and are not benchmarks on this hardware.

## Recommended stack

- **Simulator: custom day-stepped Python engine** (own code, borrowing ABIDES-Gym's reset/step and event-queue pattern). It gives direct `step(day)` control and needs no GPU. Effort: medium.
- **Simulator upgrade path: ABIDES-Gym (BSD-3)** if order-level microstructure is needed later. Effort: high.
- **Real equity prices: Futu OpenD K-line pull, cached locally** (one-time, about 100 units for 100 tickers). Fallback: Alpaca free historical bars. Effort: low.
- **Fundamentals and filings: SEC EDGAR bulk archives and XBRL companyfacts** with a descriptive User-Agent, point-in-time by acceptance date. Effort: low to medium.
- **10-K text history: EDGAR-CORPUS (1993 to 2020)**, only if the sim period needs historical text. Confirm Apache-2.0 on the dataset card. Effort: low.
- **News structure: FNSPID as a schema reference only**, with names scrambled, until its license is confirmed on the official Hugging Face card. Effort: low.
- **Synthetic companies and news: custom seeded generator** (section 4) plus a recall probe. Effort: medium.
- **Optional live paper check: Alpaca paper trading.** Simplest API, no local gateway, 200 requests/minute. Effort: low. Alternative: Futu `TrdEnv.SIMULATE` if the user already runs OpenD. Effort: medium.
- **Crypto variant only, if equities are not required: data.binance.vision plus Binance Spot testnet.** Effort: low.

Note for the user: opening Futu, Alpaca or Binance accounts is a step only the user can do. Nothing here was signed up for.
