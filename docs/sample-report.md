# Macro Risk Monitor — Long Research Report

> **Sample report** · All observations, dates and events in this example are fictional. The links identify the real indicator definitions. The example uses the long report template with simulated evidence and no AI calls.

[Back to Macro Analyzer](../README.md) · [Research context](#research-context) · [Event review](#macro-shock-intelligence) · [Interpretation](#how-the-signals-fit-together) · [Glossary](#glossary) · [Sources](#sources)

*Prepared 2025-06-16T12:00:00+00:00 (UTC). Research/education only.*

## Executive summary

Industrial output and real spending are above year-earlier levels. High-yield credit spreads widened and banks reported tighter standards. Payrolls are up year over year. Neither initial claims nor unemployment rose materially.

- **Investors demand more yield for credit risk.** Initial claims provide no clear evidence of a corresponding change for workers.
- **Lower gasoline prices free up cash at the pump.** Crude oil and pump prices moved together.
- **New mortgages cost more per dollar borrowed.** The 10-year Treasury yield moved in the same direction as mortgage rates.

### Other moves worth reviewing

| Indicator | 3-Month Change | Materiality Threshold | Threshold Multiple | Historical 75th Percentile | Historical Frequency |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Brent crude oil](https://fred.stlouisfed.org/series/DCOILBRENTEU) · 2025-06-13 | -14.00 USD/barrel · New crossing | ±10.00 USD/barrel | 1.40× | 6.45 USD/barrel | 0% (0/20) |
| [WTI crude oil](https://fred.stlouisfed.org/series/DCOILWTICO) · 2025-06-13 | -12.00 USD/barrel · New crossing | ±10.00 USD/barrel | 1.20× | 6.30 USD/barrel | 5% (1/20) |
| [Oil disruption news index](https://www.matteoiacoviello.com/ai_gpr.html) · 2025-05-01 | -65.00 index points · New crossing | ±40.00 index points | 1.62× | 12.23 index points | 0% (0/20) |
| [Investment-grade corporate spread](https://fred.stlouisfed.org/series/BAMLC0A0CM) · 2025-06-13 | +18 bp · Rose again | ±15 bp | 1.20× | 13.39 bp | 5% (1/20) |

**Methodology** — The multiple is the absolute three-month change divided by the indicator’s fixed materiality threshold. At least 75% of past quarterly moves were at or below the 75th percentile in size. Historical frequency shows how often past moves were at least this large in either direction. Both measures require at least 16 of 20 quarters over five years. bp means basis points and pp means percentage points.

- **Oil and disruption coverage** — Brent and WTI both fell. This shared move could ease pressure on fuel costs. Check inventories and demand before attributing the price change to supply. News coverage of oil disruptions fell. Physical supply losses require separate evidence.
- **Corporate credit** — At unchanged Treasury yields, the investment-grade spread move could raise refinancing costs even for higher-rated companies. Check actual renewal quotes.

### High-yield spread

[High-yield spread](https://fred.stlouisfed.org/series/BAMLH0A0HYM2) moved from 3.15 pp to **3.80 pp** (+0.65 pp) over three months to 2025-06-13. The absolute move was **1.30×** the ±50 bp materiality threshold. It exceeded the historical 75th percentile of 51.92 bp. Moves this large or larger occurred in 0% (0/20) of past quarters. This goes against the preceding three-month direction (-0.33 pp).

**Consistent** — [Investment-grade spread](https://fred.stlouisfed.org/series/BAMLC0A0CM) +0.18 pp (2025-06-13), [Net bank tightening](https://fred.stlouisfed.org/series/DRTSCILM) 8.00% net (2025Q1), [Real spending growth](https://fred.stlouisfed.org/series/PCEC96) -0.15 pp (2025-04-01) · **Below threshold** — [Initial claims](https://fred.stlouisfed.org/series/ICSA) -8,000 claims (2025-06-07)

- **Economy** — Companies refinancing at a higher premium may defer hiring or investment.
- **Markets** — A wider spread weighs on existing high-yield bond prices if Treasury yields hold steady.
- **Personal finance** — Check renewal quotes against the rate on debt coming due. Corporate spreads do not set household rates.
- **Watch next** — Compare the next survey of lending standards with claims and payrolls. The existing survey can predate the market move.

### Regular gasoline

[Regular gasoline](https://fred.stlouisfed.org/series/GASREGW) moved from 3.500 USD/gal to **3.180 USD/gal** (-0.320 USD/gal) over three months to 2025-06-09. The absolute move was **1.28×** the ±0.250 USD/gal materiality threshold. It exceeded the historical 75th percentile of 0.284 USD/gal. Moves this large or larger occurred in 5% (1/20) of past quarters. This continues the preceding three-month direction (-0.192 USD/gal). The reading is still higher than a year ago (+0.110 USD/gal).

**Consistent** — [Brent crude](https://fred.stlouisfed.org/series/DCOILBRENTEU) -14.000 USD/bbl (2025-06-13)

- **Economy** — Drivers have more room for other purchases, though they may save the difference.
- **Markets** — Lower fuel costs can support transport margins if contracts and hedges allow savings to reach operators.
- **Personal finance** — At 50 gallons a month, the national price change means **USD 16.00 less per month**. At that usage, fuel still costs USD 5.50 more per month than a year ago. Multiply the change in your local price by monthly gallons to check your own budget.
- **Watch next** — Check whether crude prices and the next pump reading agree. Real spending data can show whether broader demand is changing.

### 30-year fixed mortgage rate

[30-year fixed mortgage rate](https://fred.stlouisfed.org/series/MORTGAGE30US) moved from 6.40% to **6.70%** (+0.30 pp) over three months to 2025-06-12. The absolute move was **1.20×** the ±0.25 pp materiality threshold. It stayed at or below the historical 75th percentile of 0.60 pp. Moves this large or larger occurred in 70% (14/20) of past quarters. This goes against the preceding three-month direction (-0.15 pp).

**Consistent** — [10-year Treasury yield](https://fred.stlouisfed.org/series/DGS10) +0.19 pp (2025-06-13)

- **Economy** — Higher payments can price buyers out and reduce demand for housing.
- **Markets** — Homebuilders may face more pressure to offer rate concessions.
- **Personal finance** — For a new 30-year loan of USD 100,000, the change in monthly principal and interest alone would be **USD 19.77 more per month**. Compare actual loan quotes including fees. Existing fixed-rate principal and interest stay the same.
- **Watch next** — Check the next mortgage quote alongside Treasury yields. The gap can change even when Treasury yields are flat.

*Lead indicators are ranked by size relative to each threshold. Bank standards use a ±5% neutral band. Initial claims must move by at least 20,000. Other checks compare directions at different dates. They cannot establish causation. pp means percentage points.*

### Reference levels

The illustrative U.S. recession nowcast is 1.20% [D1]. It measures current conditions and gives no forward recession probability.

The high-yield spread is 3.80 percentage points. It widened by 65 basis points over three months. Its median over the preceding 10 years was 3.10 percentage points, based on 120 monthly readings. [D13]

## Since the previous saved report

Baseline prepared 2025-06-15 12:00:00 UTC (report `example-baseline`).

Unchanged readings: 24. The comparison uses the two saved snapshots only.

- **BAMLH0A0HYM2** [D13] · New observation · 2025-06-12 → 2025-06-13 · +3.70 percentage points → +3.80 percentage points (+0.10 percentage points) · 3M change +0.55 percentage points → +0.65 percentage points · **Still meets threshold** (three-month materiality threshold ±50 bp)

## Economic assessment

| Question | Assessment and evidence | What to check |
| --- | --- | --- |
| Activity | **Industrial output and real spending are above year-earlier levels**. Year-over-year growth was 2.10% for industrial production and 2.30% for real spending. INDPRO (2025-05), PCEC96 (2025-04) | Check the next spending and production releases. These two series alone cannot establish GDP growth. |
| Labor | **Payrolls are up year over year. Neither initial claims nor unemployment rose materially**. Payroll growth 1.30% YoY (+0.20 pp over three months). Over three months unemployment moved -0.10 pp, initial claims -8,000 and weekly hours +0.00. Continuing claims moved -35,000. PAYEMS (2025-05), UNRATE (2025-05), ICSA (2025-06-07), AWHAETP (2025-05), CCSA (2025-05-31) | Compare the next payroll and hours data with initial and continuing claims. |
| Inflation | **The change in core inflation is below the screen**. Core PCE inflation was 2.70% year over year, a -0.10 pp change in the rate over three months. Ten-year inflation compensation moved -0.03 pp. PCEPILFE (2025-04), T10YIE (2025-06-13) | Compare the next monthly price increases with the months dropping out of the annual rate. Breakevens include risk premiums. |
| Household demand | **Real spending growth exceeds income growth**. Spending 2.300% YoY and disposable income 1.700% YoY in 2025-04. The gap before rounding is +0.60 pp. PCEC96 (2025-04), DSPIC96 (2025-04) | Check saving rates and consumer credit before attributing a gap to borrowing or drawing down savings. |
| Credit | **High-yield credit spreads widened and banks reported tighter standards**. Three-month changes were +65 bp in high yield and +18 bp in investment grade. The net share tightening large and middle-market business loans was 8.0% for approximately 2025Q1. BAMLH0A0HYM2 (2025-06-13), BAMLC0A0CM (2025-06-13), DRTSCILM (2025Q1) | Separate changes in expected defaults and investor risk appetite. Check the next bank survey and loan demand. |
| Financial conditions | **Financial conditions are looser than their historical average**. The NFCI stands at -0.28 (+0.09 over three months). Mortgage rates moved +0.30 pp and ten-year yields +0.19 pp. NFCI (2025-06-06), MORTGAGE30US (2025-06-12), DGS10 (2025-06-13) | Check actual refinancing offers. A broad index can obscure borrower stress and cannot establish systemic stability. |
| Energy | **Lower pump prices offer near-term relief**. Over three months Brent moved -14.00 USD per barrel and gasoline -0.320 USD per gallon. DCOILBRENTEU (2025-06-13), GASREGW (2025-06-09) | Check weekly pump prices and refinery conditions. Oil prices alone cannot distinguish supply shifts from demand changes. |
| Geopolitical exposure | **Oil disruption coverage has fallen**. General coverage moved -7.0 index points and oil disruption coverage -65.0 over three months. AI_GPR (2025-05), OIL_GPR (2025-05) | Verify physical disruptions using shipments or production. Both indices draw on related news coverage. |
| Monetary policy | **Insufficient evidence**. The dashboard lacks a policy rate and a defensible neutral-rate estimate.  | Compare the real policy rate with a range of neutral estimates before assigning a stance. |

## Research context

These studies explain possible mechanisms. They cannot establish what caused this report’s changes.

- **Credit premiums** (BAMLH0A0HYM2, BAMLC0A0CM) — Spreads can reflect expected defaults and changes in investor risk appetite. The observed spread alone cannot separate them. [Federal Reserve Board · 2016-04-08](https://www.federalreserve.gov/econresdata/notes/feds-notes/2016/recession-risk-and-the-excess-bond-premium-20160408.html)

- **Oil prices** (DCOILBRENTEU, DCOILWTICO) — Oil prices respond to both supply and demand. Compare production and consumption before assigning a cause. [San Francisco Fed · 2022-11-30](https://www.frbsf.org/research-and-insights/publications/economic-letter/2022/11/oil-shocks-when-interest-rates-are-at-zero-lower-bound/)

- **Fuel and spending** (GASREGW) — Households may save a windfall from cheaper fuel if they expect prices to rebound. Check spending before inferring a demand boost. [San Francisco Fed · 2016-04-18](https://www.frbsf.org/research-and-insights/publications/economic-letter/2016/04/elusive-boost-from-cheap-oil-consumer-spending/)

- **Mortgage pricing** (MORTGAGE30US) — Interest rate volatility can raise the cost of the borrower’s option to refinance. Mortgage rates can then diverge from Treasury yields. [Dallas Fed · 2023-04-04](https://www.dallasfed.org/research/economics/2023/0404)

## How changes spread through the economy

Each check starts with the latest qualifying move in the first two completed quarters shown. Later moves must meet their own thresholds to support or contradict the proposed link. The current rolling three-month move may differ from these completed quarters. Bank survey rows show net shares for the preceding quarter. Absolute shares up to 5% indicate little change. Stale series are withheld. Timing cannot prove causation.

**Credit and household demand** — High-yield spread rose in 2024Q3. 2024Q4 consistent — weekly hours · below threshold — bank tightening, production growth, payroll growth, initial claims, real income growth, real spending growth. 2025Q1 consistent — bank tightening, weekly hours · below threshold — production growth, payroll growth, initial claims, real income growth, real spending growth.

A wider spread could constrain business financing, then payrolls and household demand. Check for tighter standards and weaker pay or spending. Improving labor and demand data challenge that reading.

| Indicator | Unit | 2024Q3 | 2024Q4 | 2025Q1 |
| --- | --- | ---: | ---: | ---: |
| High-yield spread (BAMLH0A0HYM2) | pp | +0.54 Lead | +0.03 | -0.33 |
| Bank tightening (DRTSCILM) | net % | +6.50 | +5.00 Small | +8.00 Supports |
| Production growth (INDPRO) | pp | -0.24 | -0.34 Small | -0.17 Small |
| Payroll growth (PAYEMS) | pp | -0.10 | -0.14 Small | -0.07 Small |
| Weekly hours (AWHAETP) | hours | -2.16 | -3.07 Supports | -1.52 Supports |
| Initial claims (ICSA) | claims | +16,411 | +11,789 Small | -11,200 Small |
| Real income growth (DSPIC96) | pp | -0.19 | -0.20 Small | -0.04 Small |
| Real spending growth (PCEC96) | pp | -0.26 | -0.27 Small | -0.06 Small |

**Crude oil and household costs** — No qualifying lead with a completed follow-up. Missing inputs may limit this check. Check weekly pump prices for near-term pass-through. A subsequent quarter can include other oil shocks.

| Indicator | Unit | 2024Q3 | 2024Q4 | 2025Q1 |
| --- | --- | ---: | ---: | ---: |
| Brent (DCOILBRENTEU) | USD/bbl | +5.80 | +5.20 | +7.00 |
| Gasoline (GASREGW) | USD/gal | +0.230 | +0.392 | -0.192 |
| Real spending growth (PCEC96) | pp | -0.26 | -0.27 | -0.06 |

**Treasuries and borrowing costs** — No qualifying lead with a completed follow-up. Missing inputs may limit this check.

| Indicator | Unit | 2024Q3 | 2024Q4 | 2025Q1 |
| --- | --- | ---: | ---: | ---: |
| 10-year yield (DGS10) | pp | +0.31 | -0.46 | +0.11 |
| Mortgage rate (MORTGAGE30US) | pp | +0.54 | -0.29 | -0.15 |

## Material changes across indicators

Emerging means the move crossed the limit after a smaller move. Persistent means two qualifying moves in the same direction. Fading means a move slipped below the limit. These compare adjacent three-month windows, independent of report dates. The five-year columns count qualifying changes among observed calendar quarters in two consecutive five-year blocks before the latest window. Relative size divides this move’s magnitude by the recent median absolute quarterly change. Revised histories can change these comparisons. These are descriptive measures.

| Indicator | Observed | Unit | Prior 3M | Latest 3M | Materiality Threshold ± | Pattern | Earlier 5y | Recent 5y | Relative size |
| --- | --- | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| Geopolitical Oil Disruption Risk (news index) (OIL_GPR) | 2025-05-01 | index | +32.50 | -65.00 | 40.00 | Emerging | 0/20 | 0/20 | 6.99× |
| Brent crude oil spot price (DCOILBRENTEU) | 2025-06-13 | USD/bbl | +7.00 | -14.00 | 10.00 | Emerging | 0/20 | 0/20 | 2.52× |
| High-yield option-adjusted spread (BAMLH0A0HYM2) | 2025-06-13 | pp | -0.33 | +0.65 | 0.50 | Emerging | 5/20 | 6/20 | 1.57× |
| U.S. regular gasoline retail price (GASREGW) | 2025-06-09 | USD/gal | -0.192 | -0.320 | 0.250 | Emerging | 8/20 | 7/20 | 1.40× |
| Investment-grade corporate option-adjusted spread (BAMLC0A0CM) | 2025-06-13 | pp | +0.25 | +0.18 | 0.15 | Persistent | 0/20 | 1/20 | 1.60× |
| WTI crude oil spot price (DCOILWTICO) | 2025-06-13 | USD/bbl | -7.20 | -12.00 | 10.00 | Emerging | 0/20 | 1/20 | 2.32× |
| 30-year fixed mortgage rate (MORTGAGE30US) | 2025-06-12 | pp | -0.15 | +0.30 | 0.25 | Emerging | 15/20 | 15/20 | 0.58× |
| Nonfarm payroll growth (YoY) (PAYEMS) | 2025-05-01 | pp | -0.10 | +0.20 | 0.25 | Below threshold | 0/20 | 0/20 | 2.10× |
| Net share of banks tightening business loan standards (DRTSCILM) | 2025-04-01 | pp | -1.50 | +3.00 | 5.00 | Below threshold | 0/20 | 1/20 | 4.83× |
| Unemployment rate (UNRATE) | 2025-05-01 | pp | -0.06 | -0.10 | 0.20 | Below threshold | 13/20 | 14/20 | 0.37× |
| Chicago Fed financial conditions index (NFCI) | 2025-06-06 | index | +0.13 | +0.09 | 0.20 | Below threshold | 0/20 | 0/20 | 2.36× |
| Real disposable income growth (YoY) (DSPIC96) | 2025-04-01 | pp | +0.12 | +0.20 | 0.50 | Below threshold | 0/20 | 0/20 | 1.25× |
| Initial unemployment claims (ICSA) | 2025-06-07 | claims | -11,200 | -8,000 | 20,000 | Below threshold | 5/20 | 4/20 | 0.50× |
| Industrial production growth (YoY) (INDPRO) | 2025-05-01 | pp | +0.56 | +0.40 | 1.00 | Below threshold | 0/20 | 0/20 | 1.69× |
| Core PCE inflation (YoY) (PCEPILFE) | 2025-04-01 | pp | -0.06 | -0.10 | 0.25 | Below threshold | 10/20 | 9/20 | 0.41× |
| 10-year Treasury yield (DGS10) | 2025-06-13 | pp | +0.11 | +0.19 | 0.50 | Below threshold | 0/20 | 0/20 | 0.63× |
| Continuing unemployment claims (CCSA) | 2025-05-31 | claims | -49,000 | -35,000 | 100,000 | Below threshold | 12/20 | 12/20 | 0.30× |
| Real consumer spending growth (YoY) (PCEC96) | 2025-04-01 | pp | -0.21 | -0.15 | 0.50 | Below threshold | 0/20 | 0/20 | 0.70× |
| AI Geopolitical Risk Index (AI_GPR) | 2025-05-01 | index | -4.20 | -7.00 | 25.00 | Below threshold | 0/20 | 0/20 | 0.89× |
| Henry Hub natural gas spot price (DHHNGSP) | 2025-06-13 | USD/MMBtu | +0.28 | +0.20 | 0.75 | Below threshold | 0/20 | 0/20 | 0.64× |
| 10Y minus 3M Treasury spread (T10Y3M) | 2025-06-13 | pp | -0.06 | +0.12 | 0.50 | Below threshold | 0/20 | 0/20 | 0.68× |
| Published recession probability (nowcast) (RECRISKUSP50) | 2025-05-01 | pp | +0.15 | -0.30 | 2.00 | Below threshold | 0/20 | 0/20 | 1.81× |
| Real-time Sahm Rule indicator (SAHMREALTIME) | 2025-05-01 | pp | +0.01 | -0.02 | 0.15 | Below threshold | 0/20 | 0/20 | 1.21× |
| 10-year breakeven inflation rate (T10YIE) | 2025-06-13 | pp | -0.04 | -0.03 | 0.25 | Below threshold | 0/20 | 0/20 | 0.17× |
| Average weekly hours in the private sector (AWHAETP) | 2025-05-01 | hours | +0.00 | +0.00 | 0.20 | Below threshold | 19/20 | 19/20 | 0.00× |

### How stable were the historical cutoffs?

For flagged series with sufficient history, the earlier five years set a cutoff. The next five years show how often absolute moves exceeded it. A changing frequency can reflect changing volatility. This check does not measure forecasting accuracy.

| Indicator | Earlier period | Earlier cutoff | Later period | Above earlier cutoff | Later cutoff |
| --- | --- | ---: | --- | ---: | ---: |
| [Oil disruption news index](https://www.matteoiacoviello.com/ai_gpr.html) | 2015Q1–2019Q4 | 12.37 index points | 2020Q1–2024Q4 | 5/20 | 12.23 index points |
| [Brent crude oil](https://fred.stlouisfed.org/series/DCOILBRENTEU) | 2015Q1–2019Q4 | 6.80 USD/barrel | 2020Q1–2024Q4 | 5/20 | 6.45 USD/barrel |
| [High-yield corporate spread](https://fred.stlouisfed.org/series/BAMLH0A0HYM2) | 2015Q1–2019Q4 | 49.55 bp | 2020Q1–2024Q4 | 7/20 | 51.92 bp |
| [U.S. regular gasoline retail price](https://fred.stlouisfed.org/series/GASREGW) | 2015Q1–2019Q4 | 0.283 USD/gal | 2020Q1–2024Q4 | 6/20 | 0.284 USD/gal |
| [Investment-grade corporate spread](https://fred.stlouisfed.org/series/BAMLC0A0CM) | 2015Q1–2019Q4 | 12.78 bp | 2020Q1–2024Q4 | 8/20 | 13.39 bp |
| [WTI crude oil](https://fred.stlouisfed.org/series/DCOILWTICO) | 2015Q1–2019Q4 | 6.27 USD/barrel | 2020Q1–2024Q4 | 6/20 | 6.30 USD/barrel |
| [30-year fixed mortgage rate](https://fred.stlouisfed.org/series/MORTGAGE30US) | 2015Q1–2019Q4 | 0.63 pp | 2020Q1–2024Q4 | 5/20 | 0.60 pp |

## Economic conditions

| Indicator | Current | Level | 3M change | Direction | Momentum | Economic implication |
| --- | ---: | --- | ---: | --- | --- | --- |
| Production growth [D2] | 2.10% | Positive | +0.40 pp | Higher | Increasing more slowly | Production growth strengthening |
| Unemployment [D3] | 4.20% | Middle half (10y) | -0.10 pp | Lower | Declining faster | Labor market improving |
| Core inflation [D6] | 2.70% | Lower quarter (10y) | -0.10 pp | Lower | Declining faster | Inflation pressure easing |
| Treasury spread [D7] | +0.45 pp | Positive | +0.12 pp | Higher | Turned upward | Yield curve steepening |
| Financial conditions [D8] | -0.28 index | Looser than average | +0.09 index points | Higher | Increasing more slowly | Financial conditions tightening |
| High-yield credit [D13] | +3.80 pp | Upper quarter (10y) | +0.65 pp | Higher | Turned upward | Credit spreads widening |
| Energy (Brent) [D10] | $73.00 / bbl | Middle half (10y) | -14.00 USD / bbl | Lower | Turned downward | Crude input costs falling |
| Geopolitical coverage [D24] | 106.00 index | Middle half (10y) | -7.00 index points | Lower | Declining faster | Less news attention |

Direction compares the latest reading with three months earlier. Momentum compares that move with the preceding three months. Each implication describes one indicator. Relative levels use ten years of history, falling back to five or three. Changes in rates and spreads use percentage points (pp).

## Historical context

Percentile ranks compare each latest reading with the last available observation in each prior month or bank survey quarter, excluding the current period. Parentheses show periods observed versus expected. A dash indicates insufficient coverage or a withheld reading. Source histories can be revised. Saved reports do not contribute to these ranks.

| Series | 3y rank | 5y rank | 10y rank | 20y rank | 10y median | 10y range |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| RECRISKUSP50 [D1] | 0.0 (36/36) | 0.0 (60/60) | 0.0 (120/120) | 0.0 (240/240) | 1.69% | 1.35% to 1.95% |
| INDPRO [D2] | 100.0 (36/36) | 100.0 (60/60) | 100.0 (120/120) | 100.0 (240/240) | 1.55% | 1.14% to 1.92% |
| UNRATE [D3] | 47.2 (36/36) | 53.3 (60/60) | 54.2 (120/120) | 54.6 (240/240) | 4.13% | 3.68% to 4.56% |
| SAHMREALTIME [D4] | 94.4 (36/36) | 96.7 (60/60) | 98.3 (120/120) | 99.2 (240/240) | +0.07 percentage points | +0.05 percentage points to +0.14 percentage points |
| ICSA [D5] | 50.0 (36/36) | 56.7 (60/60) | 57.5 (120/120) | 58.3 (240/240) | 213,580 claims | 188,557 claims to 239,200 claims |
| PCEPILFE [D6] | 13.9 (36/36) | 15.0 (60/60) | 15.8 (120/120) | 16.2 (240/240) | 3.03% | 2.65% to 3.39% |
| T10Y3M [D7] | 100.0 (36/36) | 100.0 (60/60) | 100.0 (120/120) | 100.0 (240/240) | -0.18 percentage points | -0.43 percentage points to +0.39 percentage points |
| NFCI [D8] | 100.0 (36/36) | 100.0 (60/60) | 100.0 (120/120) | 100.0 (240/240) | -0.36 index | -0.50 index to -0.31 index |
| DCOILWTICO [D9] | 50.0 (36/36) | 56.7 (60/60) | 58.3 (120/120) | 59.2 (240/240) | $66.85 / bbl | $58.95 / bbl to $88.20 / bbl |
| DCOILBRENTEU [D10] | 55.6 (36/36) | 60.0 (60/60) | 60.8 (120/120) | 61.7 (240/240) | $70.07 / bbl | $61.50 / bbl to $87.00 / bbl |
| DHHNGSP [D11] | 86.1 (36/36) | 88.3 (60/60) | 87.5 (120/120) | 87.5 (240/240) | $2.71 / MMBtu | $2.27 / MMBtu to $3.13 / MMBtu |
| GASREGW [D12] | 50.0 (36/36) | 56.7 (60/60) | 56.7 (120/120) | 57.1 (240/240) | $3.10 / gal | $2.75 / gal to $3.69 / gal |
| BAMLH0A0HYM2 [D13] | 100.0 (36/36) | 100.0 (60/60) | 100.0 (120/120) | 100.0 (240/240) | +3.10 percentage points | +2.48 percentage points to +3.68 percentage points |
| PCEC96 [D14] | 5.6 (36/36) | 6.7 (60/60) | 6.7 (120/120) | 7.5 (240/240) | 2.63% | 2.29% to 2.95% |
| DSPIC96 [D15] | 11.1 (36/36) | 10.0 (60/60) | 8.3 (120/120) | 7.5 (240/240) | 1.95% | 1.38% to 2.18% |
| PAYEMS [D16] | 63.9 (36/36) | 68.3 (60/60) | 67.5 (120/120) | 67.5 (240/240) | 1.22% | 1.07% to 1.37% |
| CCSA [D17] | 47.2 (36/36) | 55.0 (60/60) | 55.0 (120/120) | 55.0 (240/240) | 1,770,151 claims | 1,572,808 claims to 1,955,223 claims |
| AWHAETP [D18] | 47.2 (36/36) | 50.0 (60/60) | 50.0 (120/120) | 50.0 (240/240) | 34.30 hours | 30.77 hours to 37.67 hours |
| DRTSCILM [D19] | 100.0 (12/12) | 100.0 (20/20) | 100.0 (40/40) | 100.0 (80/80) | 3.60% | 0.91% to 6.50% |
| BAMLC0A0CM [D20] | 100.0 (36/36) | 100.0 (60/60) | 100.0 (120/120) | 100.0 (240/240) | +0.90 percentage points | +0.63 percentage points to +1.06 percentage points |
| DGS10 [D21] | 55.6 (36/36) | 60.0 (60/60) | 59.2 (120/120) | 58.3 (240/240) | 4.08% | 3.62% to 4.54% |
| MORTGAGE30US [D22] | 63.9 (36/36) | 65.0 (60/60) | 64.2 (120/120) | 63.3 (240/240) | 6.40% | 5.61% to 7.15% |
| T10YIE [D23] | 55.6 (36/36) | 60.0 (60/60) | 60.8 (120/120) | 61.7 (240/240) | 2.21% | 1.94% to 2.46% |
| AI_GPR [D24] | 61.1 (36/36) | 66.7 (60/60) | 67.5 (120/120) | 67.5 (240/240) | 99.21 index | 85.95 index to 117.20 index |
| OIL_GPR [D25] | 61.1 (36/36) | 66.7 (60/60) | 67.5 (120/120) | 68.3 (240/240) | 115.69 index | 100.05 index to 189.00 index |

## Observed economic and market data

### Recession nowcast

- **Published recession probability (nowcast)** [D1]: 1.20%, observed 2025-05-01 (**available**); 3-month change -0.30 percentage points; 12-month change -0.60 percentage points.

  - Context: Furno and Giannone / RecessionRisk.com median estimate, distributed by FRED. Probability the US is currently in recession, NOT a forecast of a new recession within the next 6–12 months. Source is external researchers, not a Federal Reserve model.

### Growth / activity

- **Industrial production growth (YoY)** [D2]: 2.10%, observed 2025-05-01 (**available**); 3-month change +0.40 percentage points; 12-month change +0.70 percentage points.

  - Context: Federal Reserve industrial production index, transformed to year-over-year percentage change; revisions may affect history.

- **Real consumer spending growth (YoY)** [D14]: 2.30%, observed 2025-04-01 (**available**); 3-month change -0.15 percentage points; 12-month change -0.40 percentage points.

  - Context: BEA inflation-adjusted spending, seasonally adjusted annual rate. Growth compares with the same month last year.

- **Real disposable income growth (YoY)** [D15]: 1.70%, observed 2025-04-01 (**available**); 3-month change +0.20 percentage points; 12-month change -0.30 percentage points.

  - Context: BEA inflation-adjusted disposable income, seasonally adjusted annual rate. National totals can differ from an individual household's experience.

### Labor market

- **Unemployment rate** [D3]: 4.20%, observed 2025-05-01 (**available**); 3-month change -0.10 percentage points; 12-month change +0.10 percentage points.

  - Context: Monthly unemployment rate; an observation, not a recession forecast.

- **Real-time Sahm Rule indicator** [D4]: +0.12 percentage points, observed 2025-05-01 (**available**); 3-month change -0.02 percentage points; 12-month change +0.06 percentage points.

  - Context: A rise of at least 0.50 percentage points is the customary Sahm trigger. This is primarily a recession-onset detection indicator, not a six-month-ahead probability forecast.

- **Initial unemployment claims** [D5]: 220,000 claims, observed 2025-06-07 (**available**); 3-month change -8,000 claims; 12-month change +9,000 claims.

  - Context: Seasonally adjusted weekly initial claims. Comparison windows are 13 and 52 weeks; release revisions remain possible.

- **Nonfarm payroll growth (YoY)** [D16]: 1.30%, observed 2025-05-01 (**available**); 3-month change +0.20 percentage points; 12-month change +0.10 percentage points.

  - Context: BLS seasonally adjusted payroll jobs. Growth measures net employment change over a year.

- **Continuing unemployment claims** [D17]: 1,800,000 claims, observed 2025-05-31 (**available**); 3-month change -35,000 claims; 12-month change +45,000 claims.

  - Context: Department of Labor seasonally adjusted insured unemployment. Excludes many unemployed workers.

- **Average weekly hours in the private sector** [D18]: 34.30 hours, observed 2025-05-01 (**available**); 3-month change +0.00 hours; 12-month change +0.10 hours.

  - Context: BLS seasonally adjusted weekly hours for all private nonfarm employees.

### Inflation

- **Core PCE inflation (YoY)** [D6]: 2.70%, observed 2025-04-01 (**available**); 3-month change -0.10 percentage points; 12-month change -0.40 percentage points.

  - Context: Derived from the published core PCE price index: (index / same month one year earlier - 1) × 100.

- **10-year breakeven inflation rate** [D23]: 2.30%, observed 2025-06-13 (**available**); 3-month change -0.03 percentage points; 12-month change +0.12 percentage points.

  - Context: St. Louis Fed market measure of inflation compensation. Risk and liquidity premiums can affect it.

### Interest rates

- **10Y minus 3M Treasury spread** [D7]: +0.45 percentage points, observed 2025-06-13 (**available**); 3-month change +0.12 percentage points; 12-month change +0.80 percentage points.

  - Context: Published Treasury yield spread in percentage points. Negative values indicate inversion; not a recession probability.

- **10-year Treasury yield** [D21]: 4.20%, observed 2025-06-13 (**available**); 3-month change +0.19 percentage points; 12-month change +0.15 percentage points.

  - Context: Federal Reserve constant maturity yield. Changes affect the valuation of fixed cash flows.

- **30-year fixed mortgage rate** [D22]: 6.70%, observed 2025-06-12 (**available**); 3-month change +0.30 percentage points; 12-month change +0.40 percentage points.

  - Context: Freddie Mac national average for new borrowing. Individual offers vary.

### Financial conditions and credit

- **Chicago Fed financial conditions index** [D8]: -0.28 index, observed 2025-06-06 (**available**); 3-month change +0.09 index points; 12-month change +0.10 index points.

  - Context: Standardized weekly financial conditions: positive is tighter than the historical average; negative is looser.

- **High-yield option-adjusted spread** [D13]: +3.80 percentage points, observed 2025-06-13 (**available**); 3-month change +0.65 percentage points; 12-month change +0.90 percentage points.

  - Context: Actual published high-yield option-adjusted spread. No Baa-to-Treasury proxy or multiplier is used.

- **Net share of banks tightening business loan standards** [D19]: 8.00%, observed 2025-04-01 (**available**); 3-month change +3.00 percentage points; 12-month change +6.00 percentage points.

  - Context: Federal Reserve survey of domestic banks on loans to large and middle-market firms. Absolute net shares up to 5% are broadly unchanged. The reported changes generally cover the quarter before the survey label.

- **Investment-grade corporate option-adjusted spread** [D20]: +1.06 percentage points, observed 2025-06-13 (**available**); 3-month change +0.18 percentage points; 12-month change +0.20 percentage points.

  - Context: ICE BofA US Corporate Index spread over the benchmark curve.

### Energy

- **WTI crude oil spot price** [D9]: $69.00 / bbl, observed 2025-06-13 (**available**); 3-month change -12.00 USD / bbl; 12-month change +3.00 USD / bbl.

  - Context: EIA Cushing WTI crude spot benchmark in USD per barrel; reported movements do not by themselves establish a geopolitical shock.

- **Brent crude oil spot price** [D10]: $73.00 / bbl, observed 2025-06-13 (**available**); 3-month change -14.00 USD / bbl; 12-month change +4.00 USD / bbl.

  - Context: EIA Brent Europe crude spot benchmark, USD per barrel. Brent and WTI can respond differently to regional and global supply factors.

- **Henry Hub natural gas spot price** [D11]: $3.10 / MMBtu, observed 2025-06-13 (**available**); 3-month change +0.20 USD / MMBtu; 12-month change +0.50 USD / MMBtu.

  - Context: EIA Henry Hub spot price in dollars per million British thermal units. Seasonality, storage and weather can drive prices independently of geopolitical events.

- **U.S. regular gasoline retail price** [D12]: $3.18 / gal, observed 2025-06-09 (**available**); 3-month change -0.32 USD / gal; 12-month change +0.11 USD / gal.

  - Context: EIA national retail regular gasoline, dollars per gallon, including taxes. Weekly data are not seasonally adjusted and are observed on Mondays.

### Geopolitical developments

- **AI Geopolitical Risk Index** [D24]: 106.00 index, observed 2025-05-01 (**available**); 3-month change -7.00 index points; 12-month change +9.00 index points.

  - Context: Monthly news-based AI-GPR index; mean 100 over 1985–2019. Captures geopolitical coverage, not the probability of a geopolitical event. Not a Federal Reserve economic forecast.

- **Geopolitical Oil Disruption Risk (news index)** [D25]: 124.00 index, observed 2025-05-01 (**available**); 3-month change -65.00 index points; 12-month change +11.00 index points.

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

Oil disruption coverage depends on the comparison window. It fell over three months but rose over a year. The index tracks news attention. Confirm any physical disruption using shipping or production data. [D25]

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

## Glossary

| Term | How to read it |
| --- | --- |
| **pp** · percentage points | Subtract the earlier rate from the latest rate. A rise from 4% to 5% is **+1 pp**, a **25% increase** relative to the starting rate. |
| **bp** · basis points | 100 basis points equal 1 pp. A rate increase of 25 bp takes 4% to 4.25%. |
| **YoY**, **MoM**, **QoQ** | Year over year compares with the same period a year earlier. Month over month and quarter over quarter compare with the previous month or quarter. |
| **Latest 3M**, **Prior 3M** | The change over the latest three months and the change over the three months immediately before them. |
| **Materiality threshold (±)** | The minimum move in either direction that flags an indicator for review. A multiple of 2× means the move was twice that size. |
| **Earlier 5y**, **Recent 5y** | Two consecutive five-year periods before the latest move, older first. **3/20** means the indicator met or exceeded its threshold in 3 of 20 observed quarters. |
| **Historical frequency** | The share of past quarters with a move at least as large as the current move in either direction. |
| **Core PCE inflation** | The percentage change in the personal consumption expenditures price index excluding food and energy. |
| **NFCI** | The Chicago Fed’s National Financial Conditions Index. Positive values mean tighter conditions than average. Negative values mean looser conditions. |
| **Energy prices** | USD means U.S. dollars. Oil is priced per barrel (bbl), gasoline per gallon (gal) and natural gas per million British thermal units (MMBtu). WTI is West Texas Intermediate crude oil. |

## Sources and methodology

Geopolitical Alpha-inspired constraint screening is an independent educational adaptation, not the author's validated proprietary framework. No custom shock probabilities, aggregate risk scores or recession forecasts are generated. News accounts and economic observations are not independently verified policy or causal evidence.

## Release timing and revisions

An age check applies when no matched calendar is available. A dash means timing was unverified. Bank survey periods approximate the preceding quarter. FRED vintage dates can differ from publication dates.

| Series | Economic period | First FRED vintage | Next scheduled release | Freshness check |
| --- | --- | --- | --- | --- |
| RECRISKUSP50 | 2025-05 | — | — | Illustrative |
| INDPRO | 2025-05 | — | — | Illustrative |
| UNRATE | 2025-05 | — | — | Illustrative |
| SAHMREALTIME | 2025-05 | — | — | Illustrative |
| ICSA | 2025-06-07 | — | — | Illustrative |
| PCEPILFE | 2025-04 | — | — | Illustrative |
| T10Y3M | 2025-06-13 | — | — | Illustrative |
| NFCI | 2025-06-06 | — | — | Illustrative |
| DCOILWTICO | 2025-06-13 | — | — | Illustrative |
| DCOILBRENTEU | 2025-06-13 | — | — | Illustrative |
| DHHNGSP | 2025-06-13 | — | — | Illustrative |
| GASREGW | 2025-06-09 | — | — | Illustrative |
| BAMLH0A0HYM2 | 2025-06-13 | — | — | Illustrative |
| PCEC96 | 2025-04 | — | — | Illustrative |
| DSPIC96 | 2025-04 | — | — | Illustrative |
| PAYEMS | 2025-05 | — | — | Illustrative |
| CCSA | 2025-05-31 | — | — | Illustrative |
| AWHAETP | 2025-05 | — | — | Illustrative |
| DRTSCILM | 2025Q1 | — | — | Illustrative |
| BAMLC0A0CM | 2025-06-13 | — | — | Illustrative |
| DGS10 | 2025-06-13 | — | — | Illustrative |
| MORTGAGE30US | 2025-06-12 | — | — | Illustrative |
| T10YIE | 2025-06-13 | — | — | Illustrative |
| AI_GPR | 2025-05 | — | — | Illustrative |
| OIL_GPR | 2025-05 | — | — | Illustrative |

### Sources
Economic values are FRED/current-source observations, not vintage replays.
News references are *reported claims*, not independently verified events.
- **D1** [Published recession probability (nowcast)](https://fred.stlouisfed.org/series/RECRISKUSP50) — FRED; observed 2025-05-01, status: available.
- **D2** [Industrial production growth (YoY)](https://fred.stlouisfed.org/series/INDPRO) — FRED; observed 2025-05-01, status: available.
- **D3** [Unemployment rate](https://fred.stlouisfed.org/series/UNRATE) — FRED; observed 2025-05-01, status: available.
- **D4** [Real-time Sahm Rule indicator](https://fred.stlouisfed.org/series/SAHMREALTIME) — FRED; observed 2025-05-01, status: available.
- **D5** [Initial unemployment claims](https://fred.stlouisfed.org/series/ICSA) — FRED; observed 2025-06-07, status: available.
- **D6** [Core PCE inflation (YoY)](https://fred.stlouisfed.org/series/PCEPILFE) — FRED; observed 2025-04-01, status: available.
- **D7** [10Y minus 3M Treasury spread](https://fred.stlouisfed.org/series/T10Y3M) — FRED; observed 2025-06-13, status: available.
- **D8** [Chicago Fed financial conditions index](https://fred.stlouisfed.org/series/NFCI) — FRED; observed 2025-06-06, status: available.
- **D9** [WTI crude oil spot price](https://fred.stlouisfed.org/series/DCOILWTICO) — U.S. Energy Information Administration (via FRED); observed 2025-06-13, status: available.
- **D10** [Brent crude oil spot price](https://fred.stlouisfed.org/series/DCOILBRENTEU) — U.S. Energy Information Administration (via FRED); observed 2025-06-13, status: available.
- **D11** [Henry Hub natural gas spot price](https://fred.stlouisfed.org/series/DHHNGSP) — U.S. Energy Information Administration (via FRED); observed 2025-06-13, status: available.
- **D12** [U.S. regular gasoline retail price](https://fred.stlouisfed.org/series/GASREGW) — U.S. Energy Information Administration (via FRED); observed 2025-06-09, status: available.
- **D13** [High-yield option-adjusted spread](https://fred.stlouisfed.org/series/BAMLH0A0HYM2) — FRED; observed 2025-06-13, status: available.
- **D14** [Real consumer spending growth (YoY)](https://fred.stlouisfed.org/series/PCEC96) — FRED; observed 2025-04-01, status: available.
- **D15** [Real disposable income growth (YoY)](https://fred.stlouisfed.org/series/DSPIC96) — FRED; observed 2025-04-01, status: available.
- **D16** [Nonfarm payroll growth (YoY)](https://fred.stlouisfed.org/series/PAYEMS) — FRED; observed 2025-05-01, status: available.
- **D17** [Continuing unemployment claims](https://fred.stlouisfed.org/series/CCSA) — FRED; observed 2025-05-31, status: available.
- **D18** [Average weekly hours in the private sector](https://fred.stlouisfed.org/series/AWHAETP) — FRED; observed 2025-05-01, status: available.
- **D19** [Net share of banks tightening business loan standards](https://fred.stlouisfed.org/series/DRTSCILM) — FRED; observed 2025-04-01, status: available.
- **D20** [Investment-grade corporate option-adjusted spread](https://fred.stlouisfed.org/series/BAMLC0A0CM) — FRED; observed 2025-06-13, status: available.
- **D21** [10-year Treasury yield](https://fred.stlouisfed.org/series/DGS10) — FRED; observed 2025-06-13, status: available.
- **D22** [30-year fixed mortgage rate](https://fred.stlouisfed.org/series/MORTGAGE30US) — FRED; observed 2025-06-12, status: available.
- **D23** [10-year breakeven inflation rate](https://fred.stlouisfed.org/series/T10YIE) — FRED; observed 2025-06-13, status: available.
- **D24** [AI Geopolitical Risk Index](https://www.matteoiacoviello.com/ai_gpr.html) — Iacoviello & Tong (2026), researcher-hosted AI-GPR; observed 2025-05-01, status: available.
- **D25** [Geopolitical Oil Disruption Risk (news index)](https://www.matteoiacoviello.com/ai_gpr.html) — Iacoviello & Tong (2026), researcher-hosted AI-GPR; observed 2025-05-01, status: available.

- **N1** Harbor authority proposes temporary cargo limits pending a council vote — Fictional port bulletin, published 2025-06-13.
- **N2** Operator reports tanker damaged near a shipping lane — Fictional shipping journal, published 2025-06-15.

## Decisions and next checks

**Bottom line** — Industrial output and real spending are above year-earlier levels. High-yield credit spreads widened and banks reported tighter standards. Payrolls are up year over year. Neither initial claims nor unemployment rose materially.

**Data coverage** — All five core areas have current readings. Release periods differ.

**Labor interpretation** — No broad labor warning from this screen. Hiring and layoffs remain unverified.

- Compare upcoming refinancing quotes with existing terms. Corporate spreads alone cannot determine your rate.
- Compare recurring expenses with take-home pay and check whether cash balances or debt financed any gap.

**Reassess** — Rising unemployment and claims alongside tighter bank standards would strengthen the credit warning. Narrower spreads and stable hiring would weaken it.