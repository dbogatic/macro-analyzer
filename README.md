# Macro Analyzer — Methodology and User Guide

Macro Analyzer is a Streamlit research application that brings together published U.S. economic and financial indicators, energy and geopolitical context, source-attributed recent news, event-level Macro Shock Intelligence, constraint analysis and source-linked research reports. Optional PostgreSQL storage preserves the generated report and its contemporaneous evidence snapshot.

**The distinction at the center of this methodology:** the application displays individual economic signals and assigns **Moderate or Severe severity to individual reported shocks**, but it **does not calculate a single overall U.S. macro-risk level, an aggregate score or a proprietary recession probability**. A severe regional event may have limited U.S. macroeconomic relevance; an event's severity is not its likelihood, economic importance, or financial-planning impact.

The displayed [`RECRISKUSP50`](https://fred.stlouisfed.org/series/RECRISKUSP50) value is a **published third-party nowcast of whether the economy is currently in recession**, not a probability the application estimates for a recession starting over the next 6–12 months.

## 1. Methodology and evidence hierarchy

```text
Published indicator observations                   Recent source-linked news
(FRED / EIA / researcher data)                      (NewsAPI, last seven days)
          |                                                    |
Values / units / date / availability               Publisher / URL / publication
          |                                                    |
          +----------------------+-----------------------------+
                                 |
                      Research evidence context
                                 |
           +---------------------+---------------------+
           |                                           |
    Macroeconomic signals                   Individual reported shocks
    (growth, labor, inflation,              (type, severity, status,
     rates, credit and energy)               confidence, possible channels)
           |                                           |
           |                               Source-linked policy constraints
           |                               (only when actor/action documented)
           +---------------------+---------------------+
                                 |
                   Short / Long research reports
                                 |
                 Optional append-only PostgreSQL history
```

The application deliberately separates **four questions**:

1. **What is observed?** Economic levels and changes with source links, observation dates, different release lags, and explicit missing/stale states.
2. **What is reported?** Specific disruptions or threats drawn from recent, attributed news and classified **event by event**. News accounts are reports, not independent confirmation.
3. **What could constrain policy responses?** Political, economic, financial, geopolitical, constitutional/legal and time constraints supported by cited articles about an identifiable decision-maker and proposed action.
4. **How could this matter economically?** Possible pathways through inflation, production, employment, growth, rates, credit, liquidity and fiscal conditions. The report identifies plausible mechanisms and neutral planning questions, not quantified causal effects or investment recommendations.

### What the term “macro risk” means in this version

| Dimension | Actual output | Boundary |
| --- | --- | --- |
| **Economic backdrop** | Observed indicator levels, 3-/12-month differences and source dates | No aggregate risk grade or validated combination weights |
| **Contemporaneous recession state** | Externally published nowcast | Not an application-generated forward recession probability |
| **A particular shock** | Reported type(s), Moderate/Severe severity, event status, evidence confidence and possible channels | Not a country-wide risk grade or an event probability |
| **Policy constraints** | Source-attributed preliminary constraint screen | Not a verified legal conclusion or outcome forecast |
| **Professional interpretation** | A source-linked report describing corroborations, tensions and limitations | No systematic economic-relevance score or personalized action |

**Corroboration is not vote-counting:** unemployment and the Sahm indicator share labor information; high-yield spreads and NFCI can reflect overlapping financial conditions. A group of correlated series is not a collection of statistically independent signals. Mixed or conflicting observations are research questions, not inputs to an undocumented scoring formula.

## 2. Indicator reference and economic significance

The active dashboard includes **13 FRED-distributed series** and **two optional researcher-hosted geopolitical indices**. FRED is the distributor, not necessarily the originator. Each source's definition, observation frequency and measured unit matter.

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

### Interpreting each indicator

| Lens | What to examine | Why it matters | Interpretation control |
| --- | --- | --- | --- |
| **External nowcast — RECRISKUSP50** | Current-recession estimate and its date | Contemporaneous cross-check against activity and labor evidence | Not a prediction for a future 6–12-month window |
| **Growth — INDPRO YoY** | Expansion, contraction and momentum in production | Weakening activity can corroborate an economic slowdown | Manufacturing and production are not equivalent to total GDP |
| **Labor — UNRATE** | Sustained change in joblessness | Broad labor deterioration may affect incomes and consumption | One-month increases can be noisy; inspect related labor series |
| **Labor — SAHMREALTIME** | Current reading and standard **0.50 percentage-point recession-onset trigger** | Detects a material increase in three-month average unemployment relative to its recent low | Recession-onset indicator, not a calibrated future probability |
| **Labor — ICSA** | Persistence of changes in weekly new claims | Potentially earlier evidence of layoffs | Weekly variability, seasonal adjustments and reporting revisions |
| **Inflation — core PCE YoY** | Inflation persistence or moderation | Purchasing power and monetary-policy trade-offs | Excludes direct food and energy; household exposure can differ |
| **Rates — T10Y3M** | Inversion and changes in the term spread | Yield-curve information about financial conditions and policy expectations | Inversion is not a recession certainty or causal proof; steepening can have different explanations |
| **Credit — high-yield OAS** | Spread level and widening/narrowing | Corporate funding stress and the market price of credit risk | Includes risk premia; not itself a default or recession probability |
| **Financial conditions — NFCI** | Index relative to its historical zero baseline and its direction | Broad financing conditions: positive readings reflect tighter-than-average conditions | Historical zero is not a crisis threshold |
| **Energy — WTI, Brent, Henry Hub** | Price levels, time patterns and differences across benchmarks | Energy-input, inflation and production-cost context | Supply, demand, weather, storage and other drivers coexist |
| **Households — regular gasoline** | Retail price changes | Illustrates a direct household cash-flow transmission channel | U.S. average, not a local household's actual expenditure |
| **Geopolitical news — AI-GPR** | Monthly news-index level and direction | Context for geopolitical attention and potential global disruption | News coverage, not war probability or an observed economic loss |
| **Oil geopolitics — Oil GPR** | Monthly news-index readings about geopolitical oil threats/acts | Helps target follow-up research on potential oil-system exposure | Does not estimate barrels lost or independently confirm a physical disruption |

### How to interpret combinations without inventing a score

The patterns below are **illustrative research prompts**, not rules automatically calculated by the dashboard or evidence of predictive accuracy.

| Observed combination | What to investigate | What it does **not** establish |
| --- | --- | --- |
| Rising initial claims + rising unemployment + rising Sahm indicator | Whether labor-market deterioration is persistent and broadening; compare production and the external nowcast | A guaranteed recession or its future probability |
| Weak industrial production + inverted 10Y–3M curve | Whether weakness in activity coincides with restrictive policy or growth expectations | That the curve caused the slowdown |
| Widening high-yield spreads + increasing NFCI | Whether credit availability, refinancing costs and liquidity conditions are deteriorating | Confirmed financial-system failure |
| Persistent core PCE inflation + higher oil and retail gasoline | Whether inflation pressures are broadening and household real purchasing power is affected | That a specific geopolitical event caused the price change |
| AI-GPR / Oil GPR rises + energy-price movement + disruption headlines | Whether cited articles actually describe a material supply, trade or security interruption | That attention or correlation alone confirms a shock |
| Improving inflation + weakening employment | The possible monetary-policy trade-off and differing data lags | One unambiguous bullish or bearish “macro regime” |

### Transformations, alignment and data quality

The calculation contract is implemented in [`data/monitor_indicators.py`](data/monitor_indicators.py), not inferred from the narrative:

- **YoY industrial production and core PCE inflation:** `100 × (current month index / same calendar month a year earlier − 1)`. A missing matching month means no fabricated YoY value.
- **3- and 12-month changes:** latest displayed value **minus** the earlier frequency-aligned displayed value. These are arithmetic differences, **not percentage returns** or risk-score points. Changes in percentages or spreads are expressed in **percentage points**; prices use their original USD units; counts are counts; researcher indices and NFCI use index points.
- **Frequency alignment:** monthly observations match the calendar month three or twelve months earlier. Weekly series use 13/52-week offsets with a seven-day comparison tolerance; daily series use date-based 3-/12-month offsets with ten-day tolerance. Missing comparisons show `n/a`.
- **Source freshness:** daily Treasury/oil/gas series become `stale` after **15 days**; daily high-yield spreads and weekly claims/NFCI/gasoline after **21 days**; monthly nowcast, production, unemployment and Sahm after **65 days**; core PCE after **75 days**; researcher geopolitical indices after **105 days**. These are operational age rules, **not** economically optimized thresholds.
- **Missing data:** each source is fetched independently; unavailable or stale values are labeled. The indicator collector requests approximately 32 months of observations, cleans/deduplicates the data and excludes future dates.
- **Historical reliability:** FRED and researcher-hosted series may be revised. A current download with historical observation dates is **not** a real-time vintage dataset; archived reports preserve what the application supplied when a report was generated, but do not themselves recreate a complete historical release-vintage database.

### Key source-definition distinctions:

- **RECRISKUSP50 is a nowcast, not a 6- or 12-month recession forecast.** Its methodology comes from external researchers, not the Federal Reserve. It is displayed as published; the application never calculates an alternative probability.
- **SAHMREALTIME is a recession-onset detection indicator, not a probability.** The conventional signal threshold is 0.50 percentage points; its readings are shown without converting them to a custom risk score.
- **NFCI, yield spreads, credit spreads, unemployment, and industrial production are indicators, not predictions.** Users interpret them together; the app does not synthesize a probability.
- **Historical FRED data may be revised.** The displayed observation date is not a reconstructed release timestamp or historical vintage. Dates differ by source frequency; stale/missing data are explicitly flagged.
- **Claims comparisons** use 13 and 52 weeks; other indicators use approximately 3- and 12-month comparisons (with frequency-specific alignment). The application reports **differences** in original displayed series units, not expected changes.

## 3. Macro Shock Intelligence, constraint analysis and reports

The main application uses published macro/energy indicators, a bounded seven-day
NewsAPI sample, and optional OpenAI-assisted research screening. These are
**source-linked interpretations**, not predictions, independent fact verification
or an independent fact-checking service.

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
  financial-planning considerations. Python renders observations, changes, dates
  and citations in both modes. The optional AI step selects predefined conditional planning
  questions about pairs of current indicators and drafts qualitative interpretations.
  Python adds citations for each pair. The prose filter rejects digits, links and
  citation markup. It cannot verify the meaning of a claim. Review interpretations
  against the cited series before use. Invalid selections or a provider
  failure leaves the deterministic report available. Event classification
  and policy screening are separate AI steps and still require human review.
- Explicitly labeled opinion pieces and common promotional headlines are excluded.
  A keyword screen separates background developments from possible threats and
  reported operational disruptions in proposed events. It can miss paraphrases
  and cannot independently confirm an incident. U.S. transmission checks describe
  evidence to look for. Policy screening requires the named actor and decision
  wording in the same cited title or description. Each constraint requires a
  short source excerpt containing a category-specific term. This conservative
  filter can miss synonyms and cannot establish that an interpretation is correct. Missing wording can leave an
  actual decision unassessed.
- The news screen ranks up to 100 recent candidates by extra keywords and
  macro terms in titles and descriptions. It keeps up to 12 matched items
  after URL and normalized title deduplication. This can miss relevant news.
  The report bibliography includes news linked to events or policy screens.
- No custom recession forecasts, macro shock probabilities, aggregate risk scores,
  scenario weights, or portfolio instructions are calculated.

## 4. Optional PostgreSQL research report archive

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
operation). This report-history schema does not modify other database tables.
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

## 5. Installation and use

Prerequisites: Python 3.11 or newer and a FRED API key. Optional NEWSAPI_KEY and OPENAI_API_KEY enable recent-news classification and AI-assisted planning questions.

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

## 6. Source code, testing and limitations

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
- [Product roadmap](docs/ROADMAP.md) — prioritized future work.

**Historical reference only:** earlier experiments are preserved separately in [Legacy Engine documentation](docs/LEGACY_ENGINE.md); they do not describe the current monitor.

### Planned methodological enhancements (not implemented)

1. Validate operational freshness tolerances against actual release calendars and flag material data revisions.
2. Extend existing 3-/12-month comparisons with explicitly defined 1-month changes, historical percentiles and transparent material-change detection.
3. Evaluate contradictory indicators and external benchmark interpretations with independently reviewed evidence.
4. Develop longitudinal event identities and source-version tracking for comparing historical reports; validate usefulness before introducing any aggregate risk grade.

### Research limitations and disclaimer

Macro Analyzer is for informational research and educational use. Published indicators and external recession estimates are not guarantees and can be revised or wrong. This project does not provide financial, legal, or tax advice, individualized recommendations, or validated market forecasts. Verify primary-source release information before professional or client-facing use.
