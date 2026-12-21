# Macro Risk Monitor — Long Research Report

> **Sample report** · All observations, dates and events in this example are fictional. The links identify the real indicator definitions. The example uses the long report template with simulated evidence and no AI calls.

[Back to Macro Analyzer](../README.md) · [Event review](#macro-shock-intelligence) · [Interpretation](#how-the-signals-fit-together) · [Sources](#sources)

*Prepared 2025-06-16T12:00:00+00:00 (UTC). Research/education only.*

## Executive summary

Three-month changes use each series’ latest observation date.

The illustrative U.S. recession nowcast is 1.20% [D1]. It measures current conditions and gives no forward recession probability.

- Industrial production growth (YoY) [D2] rose. Unemployment rate [D3] fell. Initial unemployment claims [D5] fell. If claims rise while output slows, review how long cash reserves could cover a loss of pay.

- High-yield option-adjusted spread [D13] rose. Chicago Fed financial conditions index [D8] rose. 10Y minus 3M Treasury spread [D7] rose. If credit spreads widen, compare actual renewal quotes with the household debt budget.

- Core PCE inflation (YoY) [D6] fell. U.S. regular gasoline retail price [D12] fell. WTI crude oil spot price [D9] fell. Brent crude oil spot price [D10] fell. If fuel prices rise, check transport costs separately from underlying inflation.

- AI Geopolitical Risk Index [D14] fell. Geopolitical Oil Disruption Risk (news index) [D15] fell. Check shipping volumes and delivery delays before inferring supply losses from news coverage.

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

## How the signals fit together

Industrial production growth picked up while high-yield spreads widened. The production reading describes recent activity. The spread measures the extra yield investors demand on lower-rated corporate debt. Compare upcoming borrowing quotes with existing terms to see whether this pressure reaches borrowers. [D2] [D13]

The Chicago Fed index rose but remained below zero. Financial conditions tightened over three months while remaining looser than their historical average. [D8]

WTI, Brent and regular gasoline fell over three months but remained above year-earlier levels. At unchanged fuel consumption, a household would spend less on gasoline than three months ago and more than a year ago. [D9] [D10] [D12]

Oil disruption coverage depends on the comparison window. It fell over three months but rose over a year. The index tracks news attention. Confirm any physical disruption using shipping or production data. [D15]

## Uncertainties

Release dates differ across indicators. A price change alone cannot establish that a reported event caused it. Proposed policies can change before implementation.

## Financial-planning considerations

- If production slows and new claims rise, how many months of essential bills could liquid savings cover? [D2] [D5]

- If borrowing costs rise during a job search, which upcoming debt renewals would put the most pressure on cash flow? [D13] [D3]

## What to monitor next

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
