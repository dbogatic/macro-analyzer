# How Macro Analyzer interprets economic data

[Reader guide](../README.md) · [Illustrative report](sample-report.md) · [Economic reasoning](ECONOMIC_REASONING.md) · [Development roadmap](ROADMAP.md)

Methodology version `macro-synthesis-v7` describes conditions at the time of data collection. The dashboard, both downloads and weekly archive share the same Python rules. AI can select additional planning questions in interactive reports. It has no role in determining the economic assessment, thresholds, calculations or closing actions.

## Start with the dates

The economic period describes the activity being measured. The source label is the date printed on the series. The first FRED vintage is when the value first appears in the available real-time record. Retrieval is when this application received the series. Report preparation is a separate event. The same release can appear in several saved reports.

| Coverage | Freshness decision |
| --- | --- |
| BEA real spending, disposable income and core PCE | Match the next observation month by name in the [BEA calendar](https://www.bea.gov/news/schedule). Retain the prior month until the scheduled instant. If the newer period is still absent then, mark the reading stale pending an update. |
| Payrolls, hours, unemployment, industrial production, initial and continuing claims, NFCI, mortgage rates and retail gasoline | Match the first FRED vintage to its [release calendar](https://fred.stlouisfed.org/docs/api/fred/release_dates.html). When the next date is known, the release day allows for distribution delays. An older reading after that day is stale. Age safeguards still apply. |
| Other series or unmatched schedules | Use the [documented age limits](../README.md#transformations-alignment-and-data-quality). The timing table identifies the fallback. |

Live results can change if a publisher reschedules a release. Use **Refresh indicator data** to force a new retrieval. Missing dates stay unknown. Historical inputs and injected test data bypass today's release calendars.

For covered releases and the lending survey, the app requests [FRED real-time observations](https://fred.stlouisfed.org/docs/api/fred/series_observations.html) starting 130 days before the latest observation label. It retains first and most recent raw values for changed observations, excluding truncated starting vintages. The long report displays the latest revised observation for each series where available. An index revision and a change in its calculated growth rate have different units. A prior saved report preserves the evidence available then. Historical ranks and lag checks use the latest retrieved history, which may already incorporate revisions.

## Distinguish levels, growth and changes in growth

- Year-over-year growth equals `100 × (level / level twelve months ago − 1)`. Calendar months must match.
- The three-month change in year-over-year growth is a percentage-point difference. A lower positive rate still means the level exceeds last year's.
- For BEA series the short-run annualized rate is `100 × ((level / level three months ago)^4 − 1)`. It describes the pace implied by repeating the last quarter's change. Monthly variation can move it substantially. It carries no forecast interpretation.
- For same-month real spending and disposable income, subtract income growth from spending growth before rounding. Different growth rates can reflect saving, borrowing, transfers or composition. A positive gap cannot identify how any family financed its spending.

## What the screens establish

[Thresholds](../data/trend_analysis.py) are editorial choices in each series' own units. Only six leads compete for the main briefing. Other indicators are available in the broader screen. Several related measures may respond to the same event. The app never adds up their directions into an overall risk score.

The historical check counts qualifying calendar-quarter changes in two consecutive 20-quarter blocks, ending two quarters before the observation quarter. That buffer keeps the current move out of its benchmark. A block requires at least 16 usable changes. The latest absolute three-month move divided by the recent median absolute quarterly move gives a scale comparison. Zero medians and insufficient samples yield no ratio. Weekly offsets, partial months and calendar-quarter endpoints can differ. A large ratio is a reason to investigate, without a statistical significance claim.

### Interpreting a flagged move

The fixed materiality threshold answers whether a move merits attention. The historical comparison answers how unusual its magnitude was. The latter never suppresses an otherwise eligible reading. All qualifying moves appear once in the detailed leads or the additional moves table. Brent, WTI and the oil disruption news index share one discussion. Two crude prices may reflect a common shock, and the news index measures coverage.

For example, the [fictional sample](sample-report.md#other-moves-worth-reviewing) shows a USD 14 per barrel drop in Brent. Dividing its absolute value by the USD 10 materiality threshold gives 1.40×. A change of USD 14 in the other direction gives the same multiple. A new crossing compares adjacent three-month windows. It need not be new information since the previous saved report.

1. Sort the absolute calendar-quarter changes in each five-year block with at least 16 usable observations. The historical 75th percentile is the observation at rank \`ceil(0.75 × n)\`, counting from one. The later block supplies the reader-facing benchmark.
2. Count all moves at least as large as the current absolute change, including ties. Historical frequency divides that count by the number of observed quarterly changes. The report shows the percentage and count together, for example 10% (2/20). The frequency describes this sample only. A zero count cannot establish that the move is unprecedented.
3. For flagged series with sufficient data in both blocks, freeze the earlier cutoff and count strictly larger moves in the later block. The resulting frequency indicates how selective the earlier rule would have been in the later period using today's revised history. No outcomes or predictive probabilities enter this calculation.

Threshold multiples use unrounded source changes. The tables show rounded numbers and express corporate credit moves in basis points. One percentage point equals 100 basis points. Different reference dates and rolling versus calendar-quarter endpoints can affect comparisons.

### Economic interpretation

| Question | Evidence and limits |
| --- | --- |
| Is activity growing? | Industrial production and real spending describe different parts of the economy. Check both annual growth rates and the separate direction and momentum table. Neither series measures aggregate GDP. |
| Are jobs under pressure? | Compare payroll growth with movements in unemployment, initial and continuing claims and hours. Changes in participation and weekly noise can complicate interpretation. |
| Is price pressure changing? | Compare annual core PCE with recent annualized growth and the movement in ten-year inflation compensation. [Federal Reserve research](https://www.federalreserve.gov/econres/notes/feds-notes/tips-from-tips-update-and-discussions-20190521.html) explains the risk and liquidity components of market compensation. |
| Is demand sustainable? | Compare matched real income and spending and check the gap against future saving and credit data. |
| Has credit pressure reached borrowers? | Review high-yield and investment-grade spreads, then bank standards, payrolls, claims, income and spending. Wider spreads can reflect both defaults and [investor risk appetite](https://www.federalreserve.gov/econresdata/notes/feds-notes/2016/recession-risk-and-the-excess-bond-premium-20160408.html). |
| Are financial conditions restrictive? | Read the [Chicago Fed NFCI](https://www.chicagofed.org/research/data/nfci/about) relative to zero and separately examine its movement. Treasury yields and mortgage rates describe different borrowing conditions. The panel cannot establish systemic stability. |
| Are energy costs reaching households? | Separate crude prices, pump prices and household usage. [EIA research](https://www.eia.gov/analysis/studies/gasoline/pdf/gasolinepricestudy.pdf#page=10) documents pass-through within weeks. Later quarterly pump changes are context only. |
| Is a disruption established? | News indices measure coverage. Check physical flows, production or shipping before inferring a supply loss. |
| Is monetary policy restrictive? | Withhold judgment without an appropriate policy rate, inflation expectations and a range of plausible neutral rates. |

The [October 2026 Federal Reserve lending survey](https://www.federalreserve.gov/data/sloos/sloos-202610.htm) illustrates two conventions. The October label broadly covers the preceding quarter. A net tightening share between −5% and +5% inclusive is broadly unchanged. The credit assessment uses the **share**, with positive values above that band indicating tightening. The material-change table separately shows the **change in share**. A fall from 8% to 0% describes reduced tightening, without evidence that banks eased on net.

Quarterly comparisons ask whether later observations are consistent with a hypothesis. They cannot identify a causal shock, the optimal lag or the effect size. The latest qualifying lead with a completed follow-up anchors each check. Changes inside the lead quarter cannot count as subsequent confirmation.

## Research context

The [catalog](../data/research_library.py) holds 13 original reading notes with publication dates, publishers, titles, URLs and relevant series. The Python selector matches available observations that reached their three-month threshold and excludes observation dates later than the report date. Only publications dated **before** the UTC preparation day qualify because intraday publication times are unknown. An earlier cutoff does not reconstruct historical data vintages. A historical evaluation also needs the observations available on that date.

Notes matching more qualifying series come first. Ties favor matches to featured indicators, then catalog order. This ranking measures relevance to the briefing. Related series can share information, so extra matches do not raise confidence. No match leaves the section out. The short report shows up to two notes and the long report up to four. The optional planning model receives the same selection. Python supplies the links and wording. The evidence snapshot preserves the selected notes and matching observation dates for review, even if the catalog later changes.

The research selector and the economic assessment run independently. In the [controlled labor example](ECONOMIC_REASONING.md#what-the-pilot-demonstrated), removing the notes with AI disabled changed only the research section. The [proposed evaluation](ECONOMIC_REASONING.md#proposed-acceptance-criteria) will measure whether retrieval improves a model’s interpretation beyond what it can infer from the same observations alone.

## Read the closing decision summary

The [synthesis rules](../data/economic_synthesis.py) separate **data coverage** across activity, labor, inflation, household demand and credit from the **labor interpretation**. Opposing material moves in high-yield and investment-grade spreads appear in the summary. No probability is assigned.

The labor screen requires payrolls, unemployment, initial claims and weekly hours. Continuing claims supply a separate check when available. An absent or stale reading limits coverage and cannot support a claim about longer job searches. A change in initial claims below 20,000 in either direction cannot change the labor warning or the credit briefing bullet.

Two patterns trigger closer review and a cash coverage check.

- Both unemployment and initial claims increase by at least their thresholds.
- At least two warning signs appear among weaker payrolls, shorter hours and rising continuing claims. Payrolls count once if employment is below its year-earlier level or annual growth fell by at least 0.25 percentage points over three months. Hours must fall by at least 0.20 and continuing claims must rise by at least 100,000.

An increase in continuing claims alongside little change in new claims can be consistent with longer job searches. The [St. Louis Fed explanation of claims](https://fred.stlouisfed.org/blog/2023/08/unemployment-claims-the-original-high-frequency-economic-indicator/) and [San Francisco Fed study of worker transitions](https://www.frbsf.org/research-and-insights/publications/economic-letter/2025/04/assessing-recent-rise-in-unemployment/) explain why the distinction matters. The studies do not establish these editorial cutoffs or identify the current cause. Verify hiring and layoffs separately in [JOLTS](https://www.bls.gov/jlt/jltfaq.htm) and check transitions out of unemployment.

The closing section selects at most two practical checks. A scheduled BEA release can supply a date for reassessment. The app has no household balance sheet.

## Research still needed

Evaluate alternative thresholds and lags on genuine release vintages. Predefine outcomes and horizons, compare with simple baselines on held-out periods, and report misses, false alarms and uncertainty under overlapping observations. Track hypotheses through releases before evaluating their success. Until then, treat all conclusions as descriptive and conditional.
