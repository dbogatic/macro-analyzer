# Macro Risk Monitor — Long Research Report

> **Sample report** · All observations, dates and events in this example are fictional. The links identify the real indicator definitions. The example uses the long report template with simulated evidence and no AI calls.

[Back to Macro Analyzer](../README.md) · [Event review](#macro-shock-intelligence) · [Interpretation](#how-the-signals-fit-together) · [Sources](#sources)

*Prepared 2025-06-16T12:00:00+00:00 (UTC). Research/education only.*

## Executive summary

Three-month changes use each series’ latest observation date.

The illustrative U.S. recession nowcast is 1.20% [D1]. It measures current conditions and gives no forward recession probability.

Production growth picked up and initial claims fell while high-yield spreads widened by 65 basis points. The labor readings have yet to show comparable pressure. A sustained rise in claims alongside slower production growth would change that assessment. [D2] [D3] [D5] [D13]

The high-yield spread is 3.80 percentage points. Its median over the preceding 10 years was 3.10 percentage points, based on 120 monthly readings. [D13]

- Core PCE inflation (YoY) [D6] fell. U.S. regular gasoline retail price [D12] fell. WTI crude oil spot price [D9] fell. Brent crude oil spot price [D10] fell. If fuel prices rise, check transport costs separately from underlying inflation.

- AI Geopolitical Risk Index [D14] fell. Geopolitical Oil Disruption Risk (news index) [D15] fell. Check shipping volumes and delivery delays before inferring supply losses from news coverage.

## Since the previous saved report

Baseline prepared 2025-06-15 12:00:00 UTC (report `example-baseline`).

Unchanged readings: 14. The comparison uses the two saved snapshots only.

- **BAMLH0A0HYM2** [D13] · New observation · 2025-06-12 → 2025-06-13 · +3.70 percentage points → +3.80 percentage points (+0.10 percentage points)

## Economic conditions

| Indicator | Current | Level | 3M change | Direction | Momentum | Economic implication |
| --- | ---: | --- | ---: | --- | --- | --- |
| Production growth [D2] | 2.10% | Positive | +0.40 pp | Higher | Increasing more slowly | Production growth strengthening |
| Unemployment [D3] | 4.20% | Middle half (10y) | -0.10 pp | Lower | Declining faster | Labor market improving |
| Core inflation [D6] | 2.70% | Lower quarter (10y) | -0.10 pp | Lower | Declining faster | Inflation pressure easing |
| Treasury spread [D7] | +0.45 pp | Positive | +0.12 pp | Higher | Turned upward | Yield curve steepening |
| Financial conditions [D8] | -0.28 index | Looser than average | +0.09 index points | Higher | Increasing more slowly | Financial conditions tightening |
| High-yield credit [D13] | +3.80 pp | Upper quarter (10y) | +0.65 pp | Higher | Turned upward | Credit spreads widening |
| Energy (Brent) [D10] | $73.00 / bbl | Middle half (10y) | -7.00 USD / bbl | Lower | Turned downward | Crude input costs falling |
| Geopolitical coverage [D14] | 106.00 index | Middle half (10y) | -7.00 index points | Lower | Declining more slowly | Less news attention |

Direction compares the latest reading with three months earlier. Momentum compares that move with the preceding three months. Each implication describes one indicator. Relative levels use ten years of history, falling back to five or three. Changes in rates and spreads use percentage points (pp).

## Historical context

Percentile ranks compare each latest reading with the last available observation in each prior month, excluding the reading’s own month. Parentheses show months observed versus expected. A dash indicates insufficient coverage or a withheld reading. Source histories can be revised. Saved reports do not contribute to these ranks.

| Series | 3y rank | 5y rank | 10y rank | 20y rank | 10y median | 10y range |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| RECRISKUSP50 [D1] | 0.0 (36/36) | 0.0 (60/60) | 0.0 (120/120) | 0.0 (240/240) | 1.69% | 1.35% to 1.95% |
| INDPRO [D2] | 100.0 (36/36) | 100.0 (60/60) | 100.0 (120/120) | 100.0 (240/240) | 1.55% | 1.14% to 1.92% |
| UNRATE [D3] | 47.2 (36/36) | 53.3 (60/60) | 54.2 (120/120) | 54.6 (240/240) | 4.13% | 3.68% to 4.56% |
| SAHMREALTIME [D4] | 94.4 (36/36) | 96.7 (60/60) | 98.3 (120/120) | 99.2 (240/240) | +0.07 percentage points | +0.05 percentage points to +0.14 percentage points |
| ICSA [D5] | 50.0 (36/36) | 56.7 (60/60) | 57.9 (120/120) | 58.3 (240/240) | 213,500 claims | 189,000 claims to 239,000 claims |
| PCEPILFE [D6] | 13.9 (36/36) | 15.0 (60/60) | 15.8 (120/120) | 16.2 (240/240) | 3.03% | 2.65% to 3.39% |
| T10Y3M [D7] | 100.0 (36/36) | 100.0 (60/60) | 100.0 (120/120) | 100.0 (240/240) | -0.18 percentage points | -0.43 percentage points to +0.39 percentage points |
| NFCI [D8] | 100.0 (36/36) | 100.0 (60/60) | 100.0 (120/120) | 100.0 (240/240) | -0.36 index | -0.50 index to -0.31 index |
| DCOILWTICO [D9] | 50.0 (36/36) | 56.7 (60/60) | 58.3 (120/120) | 59.2 (240/240) | $66.85 / bbl | $58.95 / bbl to $78.60 / bbl |
| DCOILBRENTEU [D10] | 55.6 (36/36) | 60.0 (60/60) | 60.8 (120/120) | 61.7 (240/240) | $70.07 / bbl | $61.50 / bbl to $80.00 / bbl |
| DHHNGSP [D11] | 86.1 (36/36) | 88.3 (60/60) | 87.5 (120/120) | 87.5 (240/240) | $2.71 / MMBtu | $2.27 / MMBtu to $3.13 / MMBtu |
| GASREGW [D12] | 50.0 (36/36) | 56.7 (60/60) | 56.7 (120/120) | 57.1 (240/240) | $3.10 / gal | $2.75 / gal to $3.53 / gal |
| BAMLH0A0HYM2 [D13] | 100.0 (36/36) | 100.0 (60/60) | 100.0 (120/120) | 100.0 (240/240) | +3.10 percentage points | +2.48 percentage points to +3.68 percentage points |
| AI_GPR [D14] | 61.1 (36/36) | 66.7 (60/60) | 67.5 (120/120) | 67.5 (240/240) | 99.21 index | 85.95 index to 122.80 index |
| OIL_GPR [D15] | 61.1 (36/36) | 66.7 (60/60) | 67.5 (120/120) | 68.3 (240/240) | 115.69 index | 100.05 index to 152.80 index |

## Observed economic and market data

### Recession nowcast

- **Published recession probability (nowcast)** [D1]: 1.20%, observed 2025-05-01 (**available**); 3-month change -0.30 percentage points; 12-month change -0.60 percentage points.

  - Context: Furno and Giannone / RecessionRisk.com median estimate, distributed by FRED. Probability the US is currently in recession, NOT a forecast of a new recession within the next 6–12 months. Source is external researchers, not a Federal Reserve model.

### Growth / activity

- **Industrial production growth (YoY)** [D2]: 2.10%, observed 2025-05-01 (**available**); 3-month change +0.40 percentage points; 12-month change +0.70 percentage points.

  - Context: Federal Reserve industrial production index, transformed to year-over-year percentage change; revisions may affect history.

### Labor market

- **Unemployment rate** [D3]: 4.20%, observed 2025-05-01 (**available**); 3-month change -0.10 percentage points; 12-month change +0.10 percentage points.

  - Context: Monthly unemployment rate; an observation, not a recession forecast.

- **Real-time Sahm Rule indicator** [D4]: +0.12 percentage points, observed 2025-05-01 (**available**); 3-month change -0.02 percentage points; 12-month change +0.06 percentage points.

  - Context: A rise of at least 0.50 percentage points is the customary Sahm trigger. This is primarily a recession-onset detection indicator, not a six-month-ahead probability forecast.

- **Initial unemployment claims** [D5]: 220,000 claims, observed 2025-06-07 (**available**); 3-month change -8,000 claims; 12-month change +9,000 claims.

  - Context: Seasonally adjusted weekly initial claims. Comparison windows are 13 and 52 weeks; release revisions remain possible.

### Inflation

- **Core PCE inflation (YoY)** [D6]: 2.70%, observed 2025-05-01 (**available**); 3-month change -0.10 percentage points; 12-month change -0.40 percentage points.

  - Context: Derived from the published core PCE price index: (index / same month one year earlier - 1) × 100.

### Interest rates

- **10Y minus 3M Treasury spread** [D7]: +0.45 percentage points, observed 2025-06-13 (**available**); 3-month change +0.12 percentage points; 12-month change +0.80 percentage points.

  - Context: Published Treasury yield spread in percentage points. Negative values indicate inversion; not a recession probability.

### Financial conditions and credit

- **Chicago Fed financial conditions index** [D8]: -0.28 index, observed 2025-06-07 (**available**); 3-month change +0.09 index points; 12-month change +0.10 index points.

  - Context: Standardized weekly financial conditions: positive is tighter than the historical average; negative is looser.

- **High-yield option-adjusted spread** [D13]: +3.80 percentage points, observed 2025-06-13 (**available**); 3-month change +0.65 percentage points; 12-month change +0.90 percentage points.

  - Context: Actual published high-yield option-adjusted spread. No Baa-to-Treasury proxy or multiplier is used.

### Energy

- **WTI crude oil spot price** [D9]: $69.00 / bbl, observed 2025-06-13 (**available**); 3-month change -6.00 USD / bbl; 12-month change +3.00 USD / bbl.

  - Context: EIA Cushing WTI crude spot benchmark in USD per barrel; reported movements do not by themselves establish a geopolitical shock.

- **Brent crude oil spot price** [D10]: $73.00 / bbl, observed 2025-06-13 (**available**); 3-month change -7.00 USD / bbl; 12-month change +4.00 USD / bbl.

  - Context: EIA Brent Europe crude spot benchmark, USD per barrel. Brent and WTI can respond differently to regional and global supply factors.

- **Henry Hub natural gas spot price** [D11]: $3.10 / MMBtu, observed 2025-06-13 (**available**); 3-month change +0.20 USD / MMBtu; 12-month change +0.50 USD / MMBtu.

  - Context: EIA Henry Hub spot price in dollars per million British thermal units. Seasonality, storage and weather can drive prices independently of geopolitical events.

- **U.S. regular gasoline retail price** [D12]: $3.18 / gal, observed 2025-06-07 (**available**); 3-month change -0.22 USD / gal; 12-month change +0.11 USD / gal.

  - Context: EIA national retail regular gasoline, dollars per gallon, including taxes. Weekly data are not seasonally adjusted and are observed on Mondays.

### Geopolitical developments

- **AI Geopolitical Risk Index** [D14]: 106.00 index, observed 2025-05-01 (**available**); 3-month change -7.00 index points; 12-month change +9.00 index points.

  - Context: Monthly news-based AI-GPR index; mean 100 over 1985–2019. Captures geopolitical coverage, not the probability of a geopolitical event. Not a Federal Reserve economic forecast.

- **Geopolitical Oil Disruption Risk (news index)** [D15]: 124.00 index, observed 2025-05-01 (**available**); 3-month change -18.00 index points; 12-month change +11.00 index points.

  - Context: Researcher-classified geopolitical threats or acts related to oil supply disruptions in newspaper coverage. It is an index, not a realized oil-supply loss or a probability.

## Macro Shock Intelligence

**Assessment status:** Assessed (illustrative assessment)

A proposed port restriction could affect shipping schedules.

*Limitations:* This scenario uses a single fictional bulletin.

### Watchlist · unverified incident reports

These claims warrant checks before assigning severity or inferring a U.S. impact.

**Shipping** — Operator reports tanker damaged near a shipping lane [N2]

A sustained diversion could raise freight and fuel costs for U.S. importers. Check operator or port notices and independent vessel transit or diversion data. A correction would undermine the incident claim. Normal transit volumes weaken the disruption case.

### E1: Proposed cargo limits at a regional port

**Type(s):** Trade/supply chain

**Severity:** Moderate | **Event status:** Emerging threat | **Evidence confidence:** Low

**Potential transmission channels (not observed causation):** Trade/production

**Evidence:** [N1]

**Method:** illustrative assessment. The proposal could lengthen delivery times for importers if carriers cannot reroute shipments.

*Uncertainty:* The bulletin reports no closures or delays. The volume of U.S. cargo exposed is unknown.

## Policy constraints and possible responses

### E1 · Proposed cargo limits at a regional port

**Policy actor:** Harbor authority

**Reported/proposed action:** Temporary cargo limits

**Action evidence:** [N1]

- **Political (Limits; Uncertain)**: The proposal awaits a council vote. ([N1]) — attributed report, not verified bindingness.

- Conditional outcome (not forecast): If the council rejects the proposal, the proposed limits would not take effect.

- Observable monitoring trigger: Check the council decision and subsequent carrier schedules.

## Conditional scenarios

Each test uses three-month changes at the latest available dates. Confirmation requires all listed directions together. All three moving the opposite way invalidates the pattern. Flat moves are neutral. Missing or stale inputs prevent a conclusion. These screens carry no probabilities.

### Strengthening activity · Mixed evidence

**Observed** — Production growth higher [D2], Initial claims lower [D5], High-yield spread higher [D13].

**Confirm** — Production growth higher, Initial claims lower, High-yield spread lower.

**Invalidate** — Production growth lower, Initial claims higher, High-yield spread higher.

Improving output growth and fewer claims could support demand if credit pressure also eases. Check actual hours and pay before revising income assumptions.

### Growth slowdown · Opposite pattern

**Observed** — Production growth higher [D2], Initial claims lower [D5], Unemployment rate lower [D3].

**Confirm** — Production growth lower, Initial claims higher, Unemployment rate higher.

**Invalidate** — Production growth higher, Initial claims lower, Unemployment rate lower.

Weaker production and labor readings could signal greater risk of income interruptions. Compare accessible cash with essential expenses under a temporary loss of pay.

### Energy and inflation pressure · Opposite pattern

**Observed** — Brent lower [D10], Core inflation lower [D6], Production growth higher [D2].

**Confirm** — Brent higher, Core inflation higher, Production growth lower.

**Invalidate** — Brent lower, Core inflation lower, Production growth higher.

Fuel costs could strain budgets while growth slows. Core inflation excludes direct energy costs. Separate fuel spending from other recurring bills and check supplier quotes.

### Financial tightening · Mixed evidence

**Observed** — High-yield spread higher [D13], Financial conditions index higher [D8], Initial claims lower [D5].

**Confirm** — High-yield spread higher, Financial conditions index higher, Initial claims higher.

**Invalidate** — High-yield spread lower, Financial conditions index lower, Initial claims lower.

Tighter credit alongside rising claims could complicate refinancing. Check loan reset dates and actual lender offers against an income interruption.

## How the signals fit together

Industrial production growth picked up while high-yield spreads widened. The production reading describes recent activity. The spread measures the extra yield investors demand on lower-rated corporate debt. Compare upcoming borrowing quotes with existing terms to see whether this pressure reaches borrowers. [D2] [D13]

The Chicago Fed index rose but remained below zero. Financial conditions tightened over three months while remaining looser than their historical average. [D8]

WTI, Brent and regular gasoline fell over three months but remained above year-earlier levels. At unchanged fuel consumption, a household would spend less on gasoline than three months ago and more than a year ago. [D9] [D10] [D12]

Oil disruption coverage depends on the comparison window. It fell over three months but rose over a year. The index tracks news attention. Confirm any physical disruption using shipping or production data. [D15]

## Uncertainties

Release dates differ across indicators. A price change alone cannot establish that a reported event caused it. Proposed policies can change before implementation.

## Financial-planning considerations

### Planning questions

- If production slows and new claims rise, how many months of essential bills could liquid savings cover? [D2] [D5]

- If borrowing costs rise during a job search, which upcoming debt renewals would put the most pressure on cash flow? [D13] [D3]

### Inputs to verify

- Use accessible cash and essential monthly outflows after reliable replacement income. A production reading alone cannot establish cash coverage.
- Use each renewal date, outstanding balance and lender quote. Corporate spreads do not set a household’s borrowing rate.

## What to monitor next

- [N2] Check operator or port notices and independent vessel transit or diversion data.

- E1 · Check U.S. import lead times and factory output for supply interruptions.

## Sources and methodology

Geopolitical Alpha-inspired constraint screening is an independent educational adaptation, not the author's validated proprietary framework. No custom shock probabilities, aggregate risk scores or recession forecasts are generated. News accounts and economic observations are not independently verified policy or causal evidence.

### Sources
The figures above are synthetic. Use the linked series to explore published observations.
The fictional bulletin illustrates how the report cites news.
- **D1** [Published recession probability (nowcast)](https://fred.stlouisfed.org/series/RECRISKUSP50) — FRED; observed 2025-05-01, status: available.
- **D2** [Industrial production growth (YoY)](https://fred.stlouisfed.org/series/INDPRO) — FRED; observed 2025-05-01, status: available.
- **D3** [Unemployment rate](https://fred.stlouisfed.org/series/UNRATE) — FRED; observed 2025-05-01, status: available.
- **D4** [Real-time Sahm Rule indicator](https://fred.stlouisfed.org/series/SAHMREALTIME) — FRED; observed 2025-05-01, status: available.
- **D5** [Initial unemployment claims](https://fred.stlouisfed.org/series/ICSA) — FRED; observed 2025-06-07, status: available.
- **D6** [Core PCE inflation (YoY)](https://fred.stlouisfed.org/series/PCEPILFE) — FRED; observed 2025-05-01, status: available.
- **D7** [10Y minus 3M Treasury spread](https://fred.stlouisfed.org/series/T10Y3M) — FRED; observed 2025-06-13, status: available.
- **D8** [Chicago Fed financial conditions index](https://fred.stlouisfed.org/series/NFCI) — FRED; observed 2025-06-07, status: available.
- **D9** [WTI crude oil spot price](https://fred.stlouisfed.org/series/DCOILWTICO) — U.S. Energy Information Administration (via FRED); observed 2025-06-13, status: available.
- **D10** [Brent crude oil spot price](https://fred.stlouisfed.org/series/DCOILBRENTEU) — U.S. Energy Information Administration (via FRED); observed 2025-06-13, status: available.
- **D11** [Henry Hub natural gas spot price](https://fred.stlouisfed.org/series/DHHNGSP) — U.S. Energy Information Administration (via FRED); observed 2025-06-13, status: available.
- **D12** [U.S. regular gasoline retail price](https://fred.stlouisfed.org/series/GASREGW) — U.S. Energy Information Administration (via FRED); observed 2025-06-07, status: available.
- **D13** [High-yield option-adjusted spread](https://fred.stlouisfed.org/series/BAMLH0A0HYM2) — FRED; observed 2025-06-13, status: available.
- **D14** [AI Geopolitical Risk Index](https://www.matteoiacoviello.com/ai_gpr.html) — Iacoviello & Tong (2026), researcher-hosted AI-GPR; observed 2025-05-01, status: available.
- **D15** [Geopolitical Oil Disruption Risk (news index)](https://www.matteoiacoviello.com/ai_gpr.html) — Iacoviello & Tong (2026), researcher-hosted AI-GPR; observed 2025-05-01, status: available.
- **N1** Harbor authority proposes temporary cargo limits pending a council vote — Fictional port bulletin, published 2025-06-13.
- **N2** Operator reports tanker damaged near a shipping lane — Fictional shipping journal, published 2025-06-15.
