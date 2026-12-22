# Macro Analyzer

Macro Analyzer is a Streamlit research dashboard for tracking U.S. economic conditions and assessing how reported disruptions could affect households and businesses. Compare **25 indicators**, review recent news alongside its sources, and download a short or long Markdown report. An optional PostgreSQL archive preserves each saved report and the evidence available when it was prepared.

**[Read a sample long report](docs/sample-report.md)** · See how rising credit spreads, stronger production and a proposed port restriction appear in a report built from fictional data.

[Quick start](#quick-start) · [Economic methodology](docs/ECONOMIC_METHODOLOGY.md) · [Economic reasoning](docs/ECONOMIC_REASONING.md) · [Current capabilities](#current-capabilities) · [News and reports](#news-and-reports) · [PostgreSQL archive](#postgresql-archive) · [Indicator reference](#indicator-reference) · [Testing](#testing) · [Development plan](#development-plan)

## Current capabilities

Generate a report **on demand** or [schedule weekly reports on Windows](#weekly-reports-on-windows). You can start with a FRED key alone and add news, AI assistance and report history independently.

| Research question | What the monitor shows |
| --- | --- |
| What is the overall assessment? | Both reports end with **Decisions and next checks**. The long report separates nine economic questions, identifies missing evidence and records release dates and revisions. |
| What matters for readers? | Up to three changes with dated evidence, counterevidence and implications for the economy, financial markets and personal finances. |
| What changed? | Three- and twelve-month moves, direction and momentum. With archive access, compare readings with the last saved report. |
| How unusual is it? | Historical ranks over 3, 5, 10 and 20 years where coverage permits. Published series supply the history, so a new archive can show context immediately. |
| Which reports need follow-up? | A watchlist flags unverified physical incidents. Event assessments link to sources and identify possible U.S. transmission channels. |
| What evidence would change the interpretation? | Four conditional scenarios show the observations that support or contradict each pattern and flag missing evidence. |
| What should a planner check? | Questions about income, expenses and refinancing identify household information still needed. The app does not calculate personal outcomes. |

For example, a widening credit spread and falling unemployment claims can coexist. With a current reading for the Chicago Fed index, the financial tightening screen shows mixed evidence in that case. The [sample report](docs/sample-report.md#conditional-scenarios) shows how to review the individual signals.

## Development plan

**Research pilot.** The [local library](data/research_library.py) links material indicator changes to 13 curated research notes. See [Research context in the sample report](docs/sample-report.md#research-context). Python determines the executive assessment and closing actions. The optional AI uses the selected notes for planning questions and possible explanations.

In a [simulated labor test](docs/ECONOMIC_REASONING.md#what-the-pilot-demonstrated), removing research left the conclusions unchanged. The next step is to test whether access to research helps a model recognize conflicting signals and identify the evidence that would resolve them. See the [comparison plan](docs/ECONOMIC_REASONING.md#proposed-acceptance-criteria) and [development roadmap](docs/ROADMAP.md#next-development-cycle).

## Quick start

Use Python 3.11 or later and a FRED API key. Run these commands from the repository root.

**Windows PowerShell**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

**macOS or Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
test -f .env || cp .env.example .env
```

If you already use a Conda environment, activate it in place of creating a virtual environment. Install the dependencies and keep your existing `.env` file.

Edit `.env` in the project root. Replace the FRED placeholder and **clear unused optional values**, including the sample API keys in [`.env.example`](.env.example). Keep real credentials out of Git.

| Variable | When to set it |
| --- | --- |
| `FRED_API_KEY` | Required to open the monitor and load the economic series. |
| `NEWSAPI_KEY` | Enables the recent headline feed. |
| `OPENAI_API_KEY` | Enables AI-assisted planning analysis. With news access, it also enables event classification and policy screening. |
| `DATABASE_URL` | PostgreSQL connection URL for optional report history. |
| `REPORT_HISTORY_ACCESS_TOKEN` | Shared archive password. Set it together with `DATABASE_URL`. |

```bash
python -m streamlit run app.py
```

Open the URL printed in the terminal, typically [localhost:8501](http://localhost:8501). Restart Streamlit after changing environment settings.

### Your first report

1. Start with the **Three-month briefing**. Review the counts of **available**, **stale** and **unavailable** sources. Open an indicator tab to check the observation date, chart and original source.
2. Optionally enter up to three comma-separated news keywords. Use **Refresh news and reassess shock** to update the sample. News and assessment results are cached for 30 minutes. **Refresh indicator data** reloads the indicators, which are cached for six hours.
3. Review the event evidence. Choose **Automatic** or **Manual override**. A manual judgment requires a written rationale, and the app leaves its policy constraints unassessed.
4. Choose a report length. To keep a permanent copy in PostgreSQL, [unlock the archive](#postgresql-archive) before generating.
5. Click **Generate report**, then **Download Markdown report**. Refreshing the dashboard does not regenerate an existing report. Generate again to include changed data or judgments.

| Mode | Contents |
| --- | --- |
| **Short** | Executive summary, economic conditions, compact indicator and scenario tables, watchlist, event evidence, selected constraints and a planning question when data permits. |
| **Long** | Adds historical ranks and ranges, observation dates, twelve-month changes, source notes, scenario mechanisms, policy follow-up and monitoring checks. |

## Reading the briefing

Read the **Executive summary** for the economic assessment and **Decisions and next checks** for data coverage, limits on the labor interpretation, up to two practical checks and evidence that could change the assessment. The [methodology](docs/ECONOMIC_METHODOLOGY.md) documents the limits of each interpretation.

The dashboard and both downloads use the [same rules](data/reader_briefing.py), even with AI disabled and an empty archive. A move qualifies when its absolute three-month change reaches the threshold below. The top three are ordered by the size of the change divided by that threshold. Ties follow table order. These editorial choices have no validated predictive meaning. The complete indicator table remains available even when no move qualifies.

| Lead indicator | Threshold in either direction | What would support the interpretation? |
| --- | ---: | --- |
| High-yield spread | 0.50 percentage points | If spreads widen, look for higher initial claims, wider investment-grade spreads, a net tightening share above 5% and lower real spending growth. |
| Unemployment | 0.20 percentage points | If unemployment rises, look for lower payroll growth, higher continuing claims and fewer weekly hours. |
| Real consumer spending growth | 0.50 percentage points | Compare the direction with real income, payroll and industrial production growth. |
| Core PCE inflation | 0.25 percentage points | Compare with the direction of ten-year inflation compensation. The time horizons differ. |
| Regular gasoline | USD 0.25 per gallon | Compare with the direction of Brent crude. |
| 30-year mortgage rate | 0.25 percentage points | Compare with the direction of the ten-year Treasury yield. |

The first comparison in each row drives the corresponding briefing bullet. A change of fewer than 20,000 initial claims stays below the threshold for the credit comparison. The other checks show where that reading holds up or breaks down. Expected directions reverse for a falling lead. Bank standards use the survey’s net share with a ±5% neutral band. Remaining checks use direction at two decimal places, so a small move can agree without qualifying for a headline. Related series can share inputs. Agreement across series establishes neither independence nor cause. Dates identify observations and can differ across releases. Missing or stale readings cannot confirm a trend.

The personal finance examples hold usage or borrowing constant. Fuel costs assume 50 gallons a month. Mortgage payments compare two new, fully amortizing USD 100,000 loans over 360 monthly payments at the two national rates. Only principal and interest enter the calculation. Taxes, insurance, fees and individual quotes can differ. See the [CFPB explanation of mortgage payments](https://www.consumerfinance.gov/ask-cfpb/how-does-paying-down-a-mortgage-work-en-1943/) and the [SEC guide to bond pricing](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-86).

### Material changes and follow-up quarters

The [report glossary](docs/sample-report.md#glossary) explains percentage points, basis points and the five-year comparisons. In Streamlit, open **Glossary of terms and units** under the three-month briefing.

When a move matches the library, open **Research behind the indicators** in Streamlit or **Research context** in a report. The short report includes up to two notes and the long report up to four. Each links to the original publication and names the series that prompted it. The [selection rules](docs/ECONOMIC_METHODOLOGY.md#research-context) run locally without an API key or database extension.

Open **Material changes across indicators** for all 25 [thresholds](data/trend_analysis.py). The six lead indicators above have detailed interpretations. The [additional moves table](docs/sample-report.md#other-moves-worth-reviewing) shows every other qualifying change, including leads outside the top three. Related oil prices share one interpretation, with a separate check on what the news index can establish. The long report includes the full screen. The **materiality threshold** is a fixed editorial choice for each series. A **threshold multiple** of 2× means the absolute three-month change was twice that limit. Even a large move in a news index measures coverage, without establishing a disruption.

- **Emerging** means the latest absolute change reached the threshold after a smaller move. **Persistent** requires two qualifying moves in the same direction. **Changed direction** requires two qualifying moves in opposite directions. **Fading** means the second move is below the threshold. Missing prior data cannot establish a transition.
- **Historical 75th Percentile** uses the absolute quarterly changes for that indicator in the recent five-year comparison window. **Historical Frequency** gives the share of observed quarters with an equally large or larger move in either direction. For example, 10% (2/20) means two of twenty quarterly changes matched or exceeded the current magnitude. A wide threshold multiple can still describe a common move in a volatile series. A dash and a coverage count indicate too little history.
- **Earlier 5y** and **Recent 5y** show how often a threshold was met in consecutive five-year blocks ending two calendar quarters before the observation quarter. Each block needs 16 of 20 quarterly changes. A missing quarter breaks adjacent comparisons. Frequency measures how selective a rule was in revised data. The long report also shows how often the cutoff from the earlier block was exceeded in the later block. This compares selectivity, without drawing conclusions about prediction accuracy.
- **How changes spread through the economy** compares three completed calendar quarters. Each channel starts from the latest qualifying lead with a later quarter available. A subsequent material change in the hypothesized direction supports that link. A material move the other way contradicts it. Small, stale and missing changes provide no confirmation. A new lead in the last quarter awaits follow-up.

The credit check compares high-yield spreads with bank standards, production, payrolls, hours, claims, real disposable income and spending. The other checks follow crude oil through pump prices and spending, and Treasury yields through mortgage rates. Each comparison uses a common observation quarter. Monthly series require the quarter’s final month, bank surveys describe approximately the quarter preceding their source label and weekly or daily observations must be within seven or ten days of quarter end, respectively. Release dates differ. Several signals may have the same underlying cause. New rolling changes can differ from the last completed quarter. Quarterly gasoline movements are contextual because pass-through can occur within weeks.

## Historical context and changes since the last report

Two different questions use different evidence.

| Question | Evidence | Where to look |
| --- | --- | --- |
| How unusual is this reading? | Published time series, which may be revised | **Historical percentiles, medians and ranges** in the dashboard or **Historical context** in a long report |
| What changed since I last saved a report? | The most recent earlier archived indicator snapshot | Unlock the archive, enable **Compare with previous saved report** and generate either report length |

### Reading the economic conditions table

The table separates the current level from three questions.

| Column | What it tells you | Example for unemployment falling from 4.50% to 4.20% to 4.10% at three-month intervals |
| --- | --- | --- |
| Direction | Is the latest reading higher, lower or unchanged over three months? | Lower by 0.10 percentage points |
| Momentum | How did the latest move compare with the preceding three months? | Declining more slowly, after a 0.30 percentage point drop |
| Economic implication | What does the move suggest for this indicator? | Labor market improving, with a smaller decline in unemployment |

A move from falling to rising is **Turned upward**. A rise after a flat period is **Began rising**. **Stabilized** means the latest change was zero after a nonzero move. Weekly comparisons use consecutive 13-week intervals. Direction and momentum use changes rounded to two decimal places. Missing prior changes prevent a momentum comparison. Stale readings are withheld from trend interpretation.

Production growth, the Treasury spread and the Chicago Fed index use zero as a reference. Other rows show the lower quarter (rank below 25), upper quarter (above 75) or middle half of the series. The reference window is ten years, falling back to five and then three. Each row identifies the specific indicator used. A high percentile has different meanings for unemployment and production.

### What counts as history

For each series, compare the latest reading with the last available observation in each of the prior 36, 60, 120 or 240 calendar months. The reading’s own month is excluded. The bank survey uses the previous 12, 20, 40 or 80 quarters and excludes the current quarter. Growth series use year-over-year changes throughout. The percentile is 100 times the fraction of earlier readings below the current value, counting ties as half. A rank of 80 places a reading near the top fifth of that historical distribution.

A window needs at least 90% of its periods and at least one observation in both its first and last three months. Gaps are left empty. Stale or unavailable readings have no displayed rank. The observed range covers monthly samples and may omit intramonth extremes. Historical point-in-time releases may differ from today's series.

### Comparing snapshots

The comparison matches stable series IDs and units across short and long reports, independent of row order. It distinguishes newer observations, changes to the same observation date, freshness changes and missing data. A changed value for the same date warrants checking revisions or methodology. Two reports prepared minutes apart can contain identical observations. They add no observations to the historical windows.

The comparison covers indicator readings only. It does not compare news events or attribute changes to them. The first authorized report has no baseline. An archive read error leaves the report available without a comparison. The downloaded report includes the baseline ID and earlier readings when comparison is enabled. Disable the option before generating a copy for wider circulation.

## News and reports

The news screen ranks up to 100 English-language candidates from the last seven days by keyword and topic matches. It retains up to 12 after filtering common promotions, labeled opinion pieces and duplicate URLs or titles. Coverage can be incomplete, and several outlets may repeat a single wire story.

| Report label | How to read it |
| --- | --- |
| Watchlist | An excerpt mentions a possible physical incident. Check independent operational evidence before assigning severity. |
| Background development | The excerpt provides context but lacks a clear disruption or threat signal. |
| Emerging threat | A possible disruption warrants monitoring. For example, proposed export restrictions may still require a vote. |
| Reported disruption | A source describes an operational effect. Independent confirmation may still be missing. |
| Partially assessed | Some proposed events failed evidence checks. The report retains qualifying events. |
| Unassessed | The evidence or service needed for an assessment was unavailable or insufficient. Risk remains unknown. |

The classifier proposes up to five events, each with up to three types. **Moderate** covers credible threats or uncertain disruptions. **Severe** requires a reported or resolving operational disruption and at least two distinct publishers. Evidence confidence, event status and severity are separate judgments. Severity applies to the individual event. The monitor produces no aggregate risk score or proprietary recession forecast.

### Watchlist and conditional scenarios

The watchlist screens titles and descriptions for physical incidents affecting shipping, energy supply or production. Matching claims receive priority during article selection. A tanker incident can appear even when the classifier is unavailable or a proposed Severe event fails the publisher check. Each entry identifies the potential U.S. channel, evidence to seek and evidence that would weaken the case. Personnel changes alone do not establish an operational shock. Keyword matching may miss paraphrases, indirect denials and duplicated wire stories.

Scenario checks use published data independently of the news screen and archive. The dashboard and reports evaluate these three-month directions:

| Pattern | Conditions that support it |
| --- | --- |
| Strengthening activity | Faster industrial production growth, fewer initial claims and narrower high-yield spreads |
| Growth slowdown | Slower production growth, more claims and higher unemployment |
| Energy and inflation pressure | Higher Brent and core inflation alongside slower production growth |
| Financial tightening | Wider high-yield spreads, a higher Chicago Fed financial conditions index and more claims |

All three directions must match. The opposite pattern requires all three to reverse relative to the rule. Conflicting moves give mixed evidence. Flat readings are neutral and a missing or stale input takes precedence. These are descriptive stress tests, not estimated probabilities or predictions. The inflation screen checks concurrent pressure without attributing core inflation to oil. The financial screen requires labor evidence as well as tighter credit.

### Policy constraints and U.S. effects

For each supported event the app suggests U.S. transmission checks, such as import lead times or factory output. A possible economic consequence alone does not establish a barrier to a policy decision.

The experimental policy screen looks for an actor and decision in the same cited title or description. It checks excerpts for political, economic, financial, geopolitical, constitutional or legal constraints, plus timing. Each accepted constraint has a proposed effect and strength. Literal wording checks can miss paraphrases or accept misleading matches. Review the underlying documents before drawing conclusions about legal force. This is an independent educational adaptation inspired by Marko Papic’s *Geopolitical Alpha* ([background interview](https://rpc.cfainstitute.org/blogs/enterprising-investor/2020/marko-papic-geopolitical-forecasting-in-volatile-times)).

### Reading an AI-assisted report

- `D` references identify indicator observations, `N` references identify news articles, and `E` labels identify events within a report. Follow the links in the source index to review the evidence.
- Python formats the economic figures and attaches references to indicator pairs. The **AI-assisted analysis and planning questions** option sends the selected research notes with available indicator data and lets the model select questions and explain possible links between pairs of indicators. Each explanation must mention both subjects and pass a plain-text screen for unsupported personal claims, numbers and other series. If it fails, a labeled standard explanation replaces it. Fixed household checks identify what records to consult before making any inference about cash coverage, refinancing or expenses. Check the reasoning against the cited series. The model has no household balance sheet or income history.
- Disabling that option still allows automatic news and policy screening when the relevant keys are configured. These steps send article excerpts and selected evidence to OpenAI. Leave `OPENAI_API_KEY` empty to use the monitor without OpenAI calls.
- If an AI request fails, the monitor can still produce a deterministic report. An empty news sample provides no assurance that risks are absent.

## PostgreSQL archive

The dashboard and Markdown downloads work without a database. To enable history, create a PostgreSQL database and set both values in your local `.env` or deployment secrets. Replace every placeholder, including the port if your instance uses a different one.

```dotenv
DATABASE_URL=postgresql://db_user:db_password@localhost:5432/database_name
REPORT_HISTORY_ACCESS_TOKEN=replace_with_a_long_random_secret
```

Generate a private token locally with `python -c "import secrets; print(secrets.token_urlsafe(32))"`. This token is separate from the database password. Everyone with the shared token can read the same history. Keep it private and avoid storing confidential client data.

### Save and reopen a report

1. Restart Streamlit and enter the configured token in **Private report archive access token** in the sidebar.
2. Click **Generate report**. Confirm **Saved to PostgreSQL** and an **Archived report ID**. A successful download alone does not confirm a database write.
3. In **Saved research report history**, click **Load saved reports**, select one of the latest 50 entries, then click **Open archived report**. Expand **Archived evidence and provenance** to inspect the saved JSON.

Each authorized generation appends a new UUID, Markdown, evidence snapshot, timestamps, mode, method, versions and SHA-256 checksums. Retrieval checks both hashes. A database error leaves the generated report available for download in that session.

### Weekly reports on Windows

The optional [installer](scripts/install_weekly_report.ps1) registers **Macro Analyzer Weekly Report** for Fridays at **5 PM Chicago time**. Windows must use US Central time. Run the commands from a stable checkout in your activated Python environment. The task uses that checkout, its Python installation and its local configuration on every run. Switching to a branch without the runner or moving the project will break the task.

1. Configure FRED, PostgreSQL and the archive token in the project’s private `.env`. The scheduled process runs under your signed-in Windows account with access to those secrets. No passwords enter task arguments.
2. Run `python -m scripts.weekly_report` for a live preview without database access. It prints a generation status and uses configured data sources.
3. Install once from PowerShell. Use `-At '16:30'` for a different Friday time or `-WhatIf` for a dry run.

```powershell
.\scripts\install_weekly_report.ps1 -Python (Get-Command python.exe).Source
Get-ScheduledTaskInfo -TaskName 'Macro Analyzer Weekly Report'
```

The first run is the next scheduled Friday. The computer must be available and the user signed in. Windows checks for missed starts and the task checks again at sign-in. A late run saves only the latest due Friday using data available at actual preparation time. It never recreates earlier weeks. A stable Friday ID prevents duplicate scheduled saves. Manual reports keep separate IDs. Windows retries failed runs up to three times at 15-minute intervals. No current FRED observations or an archive error causes failure. Partial outages appear in the report.

The long report compares against the most recent earlier saved report, including manual ones. It uses the same deterministic analysis, optionally checks NewsAPI for the incident watchlist and makes no AI calls. Open **Saved research report history** and look for **Weekly**. A successful task exit can also mean no report was due or that Friday was already saved. Verify the archive row below. Pause with `Disable-ScheduledTask -TaskName 'Macro Analyzer Weekly Report'` and resume with `Enable-ScheduledTask -TaskName 'Macro Analyzer Weekly Report'`.

### Verify in pgAdmin

Connect to the host, port and database in `DATABASE_URL`. Open **Schemas → public → Tables** for a default schema configuration and refresh **Tables** after the first authorized access. In the Query Tool, run the following read-only checks.

```sql
SELECT current_database(), current_schema(), inet_server_port();

SELECT report_id, created_at_utc, report_mode, report_method,
       COALESCE(evidence_json->>'origin', 'manual') AS origin,
       evidence_json->>'scheduled_for' AS scheduled_for
FROM research_reports
ORDER BY created_at_utc DESC
LIMIT 10;
```

If the table is missing, verify the connection and schema, then check the save status in Streamlit. The archive uses `research_reports` independently of the legacy forecast tables. The app initializes the table, index, trigger function and update/delete guard on first use of each store instance. Its database role needs permissions to create and maintain those objects and to select and insert records. Restrict network access and arrange backups separately.

## Methodology and evidence hierarchy

The published [RECRISKUSP50](https://fred.stlouisfed.org/series/RECRISKUSP50) nowcast estimates whether the U.S. is currently in recession. It does not estimate the chance of a recession starting in the next six or twelve months.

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

## Indicator reference

The active dashboard includes **23 FRED-distributed series** and **two optional researcher-hosted geopolitical indices**. FRED is the distributor, not necessarily the originator. Each source's definition, observation frequency and measured unit matter.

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
| Household demand | [PCEC96](https://fred.stlouisfed.org/series/PCEC96) | Real spending, monthly seasonally adjusted annual rate converted to YoY growth | BEA |
| Household income | [DSPIC96](https://fred.stlouisfed.org/series/DSPIC96) | Real disposable income, monthly seasonally adjusted annual rate converted to YoY growth | BEA |
| Labor | [PAYEMS](https://fred.stlouisfed.org/series/PAYEMS) | Seasonally adjusted monthly payroll employment converted to YoY growth | BLS |
| Labor | [CCSA](https://fred.stlouisfed.org/series/CCSA) | Weekly seasonally adjusted continuing claims | U.S. Department of Labor |
| Labor | [AWHAETP](https://fred.stlouisfed.org/series/AWHAETP) | Monthly seasonally adjusted average weekly hours of private employees | BLS |
| Credit | [DRTSCILM](https://fred.stlouisfed.org/series/DRTSCILM) | Quarterly net percentage of domestic banks tightening commercial and industrial loans to large and middle-market firms, unadjusted | Federal Reserve Board |
| Credit | [BAMLC0A0CM](https://fred.stlouisfed.org/series/BAMLC0A0CM) | Daily U.S. investment-grade corporate option-adjusted spread, percentage points | ICE Data Indices |
| Rates | [DGS10](https://fred.stlouisfed.org/series/DGS10) | Daily ten-year Treasury constant maturity yield, percent | Federal Reserve Board |
| Housing | [MORTGAGE30US](https://fred.stlouisfed.org/series/MORTGAGE30US) | Weekly U.S. 30-year fixed mortgage rate, percent | Freddie Mac |
| Inflation | [T10YIE](https://fred.stlouisfed.org/series/T10YIE) | Daily ten-year breakeven rate, percent | St. Louis Fed |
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

- **YoY industrial production, core PCE, real spending, real disposable income and payrolls:** `100 × (current month level / same calendar month a year earlier − 1)`. A missing matching month means no fabricated YoY value.
- **3- and 12-month changes:** latest displayed value **minus** the earlier frequency-aligned displayed value. These are arithmetic differences, **not percentage returns** or risk-score points. Changes in percentages or spreads are expressed in **percentage points**; prices use their original USD units; counts are counts; researcher indices and NFCI use index points.
- **Frequency alignment:** monthly and quarterly observations match the calendar month three, six or twelve months earlier. Weekly series use 13/26/52-week offsets with a seven-day comparison tolerance; daily series use date-based 3-/6-/12-month offsets with ten-day tolerance. Missing comparisons show `n/a`.
- **Source freshness** uses [matched release calendars](docs/ECONOMIC_METHODOLOGY.md#start-with-the-dates) where available. The fallback uses calendar days from the observation label. Limits are 15 days for daily Treasury, breakeven and energy series, 21 for corporate spreads, initial claims, NFCI, gasoline and mortgages, 28 for continuing claims, 65 for the nowcast, production and monthly labor series, 75 for core PCE, income and spending, 105 for geopolitical indices and 180 for the quarterly bank survey. These operational limits are separate from actual release schedules. The timing table labels the freshness rule for each series. The BEA calendar can keep a published reading available beyond the age limit while the next release is pending.
- **Missing data:** each source is fetched independently; unavailable or stale values are labeled. The indicator collector requests up to 22 years of observations to allow for publication lags and year-over-year transformations, cleans/deduplicates the data and excludes future dates.
- **Historical reliability:** FRED and researcher-hosted series may be revised. A current download with historical observation dates is **not** a real-time vintage dataset; archived reports preserve what the application supplied when a report was generated, but do not themselves recreate a complete historical release-vintage database.

## Testing

Run the same compilation and offline test checks as the pull request workflow from the project root.

```bash
python -m compileall -q .
python -m pytest -q
```

The automated archive tests use a simulated database. For a live acceptance check, generate a report against a test database, restart Streamlit, reopen the same UUID and compare the saved Markdown and evidence. A successful test leaves a permanent row in that database.

## Code guide

- `app.py` — minimal main application and caching.
- `data/indicator_context.py` — monthly reference windows, economic conditions and comparisons between archived readings.
- `data/conditional_scenarios.py` — directional tests for four scenarios and missing-data rules.
- `tests/test_indicator_context.py` and `tests/test_conditional_scenarios.py` — coverage, momentum, archive differences and scenario tests.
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

### Research limitations and disclaimer

Macro Analyzer is for informational research and educational use. Published indicators and external recession estimates are not guarantees and can be revised or wrong. This project does not provide financial, legal, or tax advice, individualized recommendations, or validated market forecasts. Verify primary-source release information before professional or client-facing use.
