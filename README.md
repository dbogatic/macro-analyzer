# Macro Analyzer — FRED Macro Risk Monitor

**Status:** Source-attributed macroeconomic risk monitor with multi-event Macro Shock Intelligence, experimental constraint screening, and short/long analytical reports. The main Streamlit application does **not** produce its own recession probabilities, three-scenario percentage weights, or proprietary economic-regime predictions.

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

## Macro Shock Intelligence, constraint screening, and reports

The main application uses published macro/energy indicators, a bounded seven-day
NewsAPI sample, and optional OpenAI-assisted research screening. These are
**source-linked interpretations**, not predictions, independent fact verification
or a revived proprietary recession/scenario engine.

**Event-level shock intelligence**

- Classifies up to five distinct events, each with up to three types: energy supply,
  financial system, geopolitical/security, trade/supply chain, monetary/fiscal policy,
  labor/economic activity, public health/climate, cyber/infrastructure, or other.
- Severity is **Moderate** (credible threat or uncertain disruption) or **Severe**
  (reported material operational disruption; at least two distinct publishers and
  reported/resolving event status required). **Unassessed** applies when screening
  is unavailable; no events in a sample is not proof of no real-world risk.
- Event status is emerging threat, reported disruption, resolving, or unclear.
  Qualitative evidence confidence is Low/Medium/High; potential transmission
  channels cover inflation, growth, employment, credit, liquidity, production,
  rates, and fiscal conditions. These are separate from severity. They are not
  probabilities or demonstrated causal effects.
- News comes from a filtered seven-day sample with original publisher, publication
  date, and article URL. Cited IDs must match eligible articles. NewsAPI and OpenAI
  outages surface as **Unassessed**, not as zero risk.
- Prices and published macroeconomic observations are **context only**; the
  application does not infer geopolitical causality from oil prices, yield spreads
  or labor-market movements.

**Papic-inspired Constraint Analysis (experimental)**

- A separate policymaker-response screen for each identified event. It checks
  **political, economic, financial, geopolitical, constitutional/legal, and time**
  constraints. Time functions as an additional overlay.
- Identifies an actor and proposed action only when a cited news article supports
  the report. Each proposed constraint requires citations from the associated
  event, with an explicit **Limits / Enables / Unclear** effect and
  **Material but nonbinding / Uncertain** strength. Headlines alone cannot establish
  that a legal restriction is actually binding.
- Records available counterevidence, conditional IF/THEN interpretations, and
  observable monitoring triggers. Natural disasters without an identifiable
  policymaker decision can be marked **Not applicable**. Missing evidence is
  **Unassessed**, not a fabricated legal, geopolitical or financial conclusion.
- The screen is an independent educational adaptation *informed by*
  Marko Papic's *Geopolitical Alpha*, not a reproduction of proprietary analysis,
  an endorsement, or a validated predictive method.
  Background: [CFA Institute interview](https://rpc.cfainstitute.org/blogs/enterprising-investor/2020/marko-papic-geopolitical-forecasting-in-volatile-times).
- The current news-only source sample **cannot independently validate** the
  legal force of constraints or the accuracy of policy assertions. Primary
  government, regulatory, and institutional documentation should be reviewed
  before client-facing claims.

**Manual review and reporting**

- The user can override a selected event or add an event with a written rationale;
  this changes the report only and is labeled **manual override**. Existing
  automated events are preserved. Automatically screened constraints are not
  asserted as verified for a manually changed event.
- **Short** and **Long** deterministic source-indexed Markdown reports include
  each event and, where supported, its linked constraints. Long reports add
  conditional outcomes, monitoring triggers, interpretation controls and neutral
  financial-planning considerations. Optional AI narratives are labeled drafts,
  and provider failures fall back to deterministic reporting.
- No custom recession forecasts, macro shock probabilities, aggregate risk scores,
  scenario weights, or portfolio instructions are calculated.

## Optional PostgreSQL research report archive

The monitor works without PostgreSQL. When configured and privately unlocked,
**Generate report** also appends the rendered Markdown and its **structured
evidence snapshot** to the separate `research_reports` table. A new UUID,
UTC creation/preparation timestamps, Short/Long mode, deterministic/AI draft
generation method, methodology/schema versions and SHA-256 integrity hashes
accompany each record. The archive does **not** modify or delete existing
forecast-history tables.

**Report history:** after unlocking, use **Load saved reports** and
**Open archived report** to retrieve the most recent 50 reports (metadata
first), view the exact saved Markdown and evidence JSON, and download the
archived Markdown. Reports are append-only; rerunning an assessment creates
a new historical record. No report is overwritten.

**Security:** the application may be hosted publicly, so saving and reading
the shared report archive both require a separately configured
`REPORT_HISTORY_ACCESS_TOKEN` entered into the sidebar. This is a single
shared-archive password, **not** per-user authentication or authorization.
Do not place client-confidential data in the archive or publish a report
history to untrusted users. Set both the token and DATABASE_URL as secure
environment/deployment secrets, never in Git. Use an appropriately secured,
least-privilege PostgreSQL database, restrict database network access and
provision backups separately. A database unavailable during generation does
not block reading/downloading the report in the current session.

**Setup:** create the database and configure both settings. On first authorized
access the app initializes only `research_reports`, its index, and a database
trigger preventing UPDATE/DELETE of archived reports. The database role needs
the associated table-creation permissions (and SELECT/INSERT for normal
operation). There is **no automatic migration of legacy forecast data**.
`DATABASE_URL` can use `postgresql://...` or `postgres://...`.
A local `.env` or appropriate deployment environment can include:

```dotenv
DATABASE_URL=postgresql://db_user:db_password@db_host:5432/database_name
REPORT_HISTORY_ACCESS_TOKEN=replace_with_long_random_secret
```

These values are examples only. Without either setting, archive operations
are disabled and report downloads still work. The archive has offline
unit tests but live database initialization/connectivity must be tested
against the intended deployment before production use.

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
- `llm/evidence_shock.py` — source-ID-backed multi-event shock assessment with no-data safeguards.
- `llm/constraint_analysis.py` — separate source-constrained policy and geopolitical constraint screening.
- `llm/monitor_report.py` — deterministic and optionally AI-assisted short/long reports.
- `data/storage/research_reports.py` — optional PostgreSQL immutable research-report archive, evidence snapshots, integrity hashes and read-only history.
- `tests/test_research_report_store.py` — offline mocked PostgreSQL archive and integrity checks.
- `tests/test_news_intelligence.py` — offline article, multi-event classification, override, and report tests.
- `tests/test_constraint_analysis.py` — offline source, applicability, counterevidence, and no-fabricated-bindingness tests.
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
