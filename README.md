# Macro Analyzer — FRED Macro Risk Monitor

**Status:** Source-attributed macroeconomic risk monitor with recent news, evidence-constrained geopolitical shock assessment, and short/long analytical reports. The main Streamlit application does **not** produce its own recession probabilities, three-scenario percentage weights, or proprietary economic-regime predictions.

Instead it retrieves published data series through the [Federal Reserve Economic Data (FRED)](https://fred.stlouisfed.org/) API. It displays **observation dates**, data freshness, 3- and 12-month changes, visual histories, and links to source definitions. It does not recommend trades, portfolios, or financial planning actions.

## What is in the current main application?

| Category | FRED series | Measurement | Source |
| --- | --- | --- | --- |
| Recession nowcast | [RECRISKUSP50](https://fred.stlouisfed.org/series/RECRISKUSP50) | **Published third-party estimate** of the probability the U.S. is **currently** in recession, in percent | Francesco Furno and Domenico Giannone / RecessionRisk.com, distributed by FRED |
| Growth | [INDPRO](https://fred.stlouisfed.org/series/INDPRO) | Year-over-year industrial production growth (derived from official index) | Federal Reserve Board |
| Labor | [UNRATE](https://fred.stlouisfed.org/series/UNRATE) | Monthly unemployment rate | Bureau of Labor Statistics |
| Labor | [SAHMREALTIME](https://fred.stlouisfed.org/series/SAHMREALTIME) | Real-time Sahm recession-onset indicator, percentage points | Claudia Sahm; FRED distribution |
| Labor | [ICSA](https://fred.stlouisfed.org/series/ICSA) | Weekly seasonally adjusted initial claims | Department of Labor |
| Inflation | [PCEPILFE](https://fred.stlouisfed.org/series/PCEPILFE) | Core PCE index, displayed as calendar-month YoY percentage change | Bureau of Economic Analysis |
| Rates | [T10Y3M](https://fred.stlouisfed.org/series/T10Y3M) | Published 10-year less 3-month Treasury spread | FRED / U.S. Treasury |
| Financial conditions | [NFCI](https://fred.stlouisfed.org/series/NFCI) | Chicago Fed National Financial Conditions Index | Federal Reserve Bank of Chicago |
| Credit | [BAMLH0A0HYM2](https://fred.stlouisfed.org/series/BAMLH0A0HYM2) | ICE BofA U.S. High Yield Option-Adjusted Spread | ICE Data Indices, distributed by FRED |
| Energy | [DCOILWTICO](https://fred.stlouisfed.org/series/DCOILWTICO) | WTI crude oil spot price, USD/barrel | EIA via FRED |
| Energy | [DCOILBRENTEU](https://fred.stlouisfed.org/series/DCOILBRENTEU) | Brent crude oil spot price, USD/barrel | EIA via FRED |
| Energy | [DHHNGSP](https://fred.stlouisfed.org/series/DHHNGSP) | Henry Hub natural gas spot price, USD/MMBtu | EIA via FRED |
| Energy | [GASREGW](https://fred.stlouisfed.org/series/GASREGW) | Weekly U.S. regular retail gasoline price, USD/gallon | EIA via FRED |
| Geopolitical risk | [AI-GPR index](https://www.matteoiacoviello.com/ai_gpr.html) | Researcher-published monthly geopolitical news-risk index (not a probability) | Matteo Iacoviello and Jonathan Tong (2026) |
| Geopolitical energy | [Oil GPR](https://www.matteoiacoviello.com/ai_gpr.html) | Researcher-published news index of geopolitical oil-supply-disruption coverage (not realized supply loss) | Matteo Iacoviello and Jonathan Tong (2026) |

**Energy and geopolitics:** Energy observations are market or retail prices. Movements are expressed in source currency units and shown with explicit observation dates; they are not converted into a custom energy-shock probability. The external [AI-GPR monthly dataset](https://www.matteoiacoviello.com/ai_gpr.html) is retrieved directly from the original researchers, not from FRED. It is based on AI classification of newspaper content, normalized to a long-run average of 100 (1985–2019). The monthly CSV provides `GPR_AI` and `GPR_OIL`; these are measures of news coverage, **not** the probability of war, a forecast of energy prices, or a count of confirmed disruptions. The importer validates expected column names, displays source attribution and stale/missing indicators, and does not impute missing data. The original researchers periodically revise historical readings, so the current file is not a point-in-time historical archive. If the source cannot be retrieved, the geopolitical panel reports unavailable observations rather than silently substituting arbitrary numbers.

**Key distinctions:**

- **RECRISKUSP50 is a nowcast, not a 6- or 12-month recession forecast.** Its methodology comes from external researchers, not the Federal Reserve. It is displayed as published; the application never calculates an alternative probability.
- **SAHMREALTIME is a recession-onset detection indicator, not a probability.** The conventional signal threshold is 0.50 percentage points; its readings are shown without converting them to a custom risk score.
- **NFCI, yield spreads, credit spreads, unemployment, and industrial production are indicators, not predictions.** Users interpret them together; the app does not synthesize a probability.
- **Historical FRED data may be revised.** The displayed observation date is not a reconstructed release timestamp or historical vintage. Dates differ by source frequency; stale/missing data are explicitly flagged.
- **Claims comparisons** use 13 and 52 weeks; other indicators use approximately 3- and 12-month comparisons (with frequency-specific alignment). The application reports **differences** in original displayed series units, not expected changes.

## News intelligence, automatic shock severity, and reports

The main application now includes optional **recent macro/geopolitical news retrieval** from NewsAPI, **automatic severity classification**, and **short or long source-indexed reports**. These are not part of the retired statistical recession model.

- NewsAPI retrieval looks at a seven-day window, exposes publication dates and clickable article links, removes invalid and duplicate articles, and accepts up to three additional keywords. The retrieval can fail or have limited coverage; missing headlines are **not** evidence that no shock exists.
- The default shock assessment is **Automatic** using OpenAI only when NEWSAPI_KEY and OPENAI_API_KEY are configured and qualifying recent articles are available. Its states are **None, Moderate, Severe, or Unassessed**. None means no material disruption was found *within this news sample*, not that the world has zero geopolitical risk. Severe requires supporting article IDs from at least two distinct publishers; this is a guardrail and not independent fact verification.
- **Disruption type** is recorded independently from **severity**. Types include energy supply, shipping/trade, military/security, sanctions/policy, financial system, or other; severity remains None, Moderate, Severe, or Unassessed. An unassessed type is shown as Unknown, not inferred from market movements. Both fields are included in short and long reports, including when the user supplies a reasoned manual override.
- Published energy prices and geopolitical indices are **context**, not proof of disruptions. The assessment cites real, retrieved article IDs, states the reasoning and limitations, and never adjusts economic weights or generates our own recession probabilities.
- **Manual override** is available. A written rationale is required. The report identifies the override as user judgment; the automated assessment remains visible.
- Reports support **Short** and **Long** modes. They use published observed values with original source dates and sourced news. A deterministic report always works without the OpenAI API. An optional OpenAI-assisted narrative is clearly labeled as a draft requiring professional verification. Markdown export is available.
- A newsfeed or LLM failure produces an explicit **Unassessed** state and a non-generative report; no fabricated severity or headline data are substituted.

## Quick start

Prerequisites: Python 3.11 or newer and a FRED API key. Optional NEWSAPI_KEY and OPENAI_API_KEY enable recent-news classification and AI-assisted narrative drafting.

```bash
pip install -r requirements.txt
```

In your project-root `.env` file (not tracked by Git):

```dotenv
FRED_API_KEY=your_own_key
NEWSAPI_KEY=your_optional_newsapi_key
OPENAI_API_KEY=your_optional_openai_api_key
```

Run:

```bash
streamlit run app.py
```

The main page automatically loads the selected FRED series. Use **Refresh indicator data** to clear the six-hour indicator-data cache and **Refresh news and reassess shock** to clear the 30-minute news/assessment cache. Individual data-source failures appear as unavailable instead of aborting the entire dashboard.

Run offline tests (no API key needed):

```bash
python -m pytest -q
```

## Architecture and status

- `app.py` — minimal main application and caching.
- `data/monitor_indicators.py` — source catalog, data acquisition, safe numeric transformations, observation dates, freshness states, comparison values.
- `ui/macro_monitor_view.py` — current dashboard and per-indicator history.
- `data/geopolitical_loader.py` — optional validated researcher CSV importer, no separate API key.
- `tests/test_energy_geopolitics.py` — offline verification of energy units, source identities, geopolitical schema, and graceful missing-data handling.
- `tests/test_macro_monitor.py` — offline tests of source provenance, alignment, staleness, no proprietary probability calculations, and error isolation.
- `data/news_intelligence.py` — fresh, filtered and attributed NewsAPI articles.
- `llm/evidence_shock.py` — source-ID-backed severity assessment with no-data safeguards.
- `llm/monitor_report.py` — deterministic and optionally AI-assisted short/long reports.
- `tests/test_news_intelligence.py` — offline article, classification, override, and report tests.
- [Model and data audit](docs/MODEL_AUDIT.md) — findings from the original proprietary macro engine.
- [Product roadmap](docs/ROADMAP.md) — prioritized future work.

### Prior versions and experimental work

**No prior research or model history has been deleted.** The previous scoring, regime, proprietary scenario probabilities, legacy backtesting, regression-based recession research, SQLite history, and PostgreSQL forecast-registry code remain in the repository for reproducibility and separate research. **They are not invoked by the current main Streamlit application.**

- [Archived legacy architecture and operation guide](docs/LEGACY_ENGINE.md).
- `forecasting/recession_model.py` and `forecasting/recession_research.py` remain experimental.
- `backtesting/` retains the historical scenario studies, including the explicitly unverified 3.5× Baa spread proxy.
- `data/storage/` retains the forecast registry; the current app does not create live forecasts or initialize forecast-database tables.

**Research result for context:** the earlier retrospective 2006–2023 experiment evaluated only 42 forecast windows and underperformed an expanding recession base-rate benchmark. This result is preserved in [legacy documentation](docs/LEGACY_ENGINE.md) and does not justify user-facing forecast probabilities.

### Next development priorities

1. Validate series freshness thresholds and alert users to meaningful revisions/publication lags.
2. Provide explicit 1/3/12-month economic changes, historical percentiles, and transparent material-change detection.
3. Add source-grounded interpretation of conflicting indicators and compare source-defined external benchmarks.
4. Build a planner-focused, evidence-linked change report; assess usefulness independently.

### Disclaimer

Macro Analyzer is for informational research and educational use. Published indicators and external recession estimates are not guarantees and can be revised or wrong. This project does not provide financial, legal, or tax advice, individualized recommendations, or validated market forecasts. Verify primary-source release information before professional or client-facing use.
