# Macro Analyzer 2.0 — Model and Data Audit

**Audit date:** 2026-12-16  
**Repository baseline:** `main` at the start of this audit.  
**Purpose:** establish what the application measures, where assumptions enter, and which outputs may be used responsibly. This is a **code and methodology audit**, not an independent empirical validation of economic predictive performance.

## Classification vocabulary

- **Observed:** source-reported economic or market observation; may be revised and has publication/observation lag.
- **Derived:** reproducible arithmetic based on observations (e.g., yield spread, year-over-year changes). Results inherit source and transformation risks.
- **Heuristic:** scores, thresholds, regimes, weights, and percentages established by model-design choices; **not a statistically calibrated probability**.
- **Experimental:** retrospective model, vintage research, or historical simulation; not a genuine previously issued live forecast.
- **Validated:** requires an independently defined target, point-in-time inputs, credible benchmark, and sufficient out-of-sample evidence. **No Macro Analyzer 2.0 recession probability or scenario probability currently meets this standard.**

## Output inventory and traceability

| Output | Primary code / data | Type | Known evidence boundary |
| --- | --- | --- | --- |
| Unemployment, fed funds, Treasury yields, CPI and core PCE | `config/fred_series.py`, `data/loaders/fred_loader.py`, FRED | Observed; price indices transformed to YoY | Latest-value API discards observation date; data are asynchronous and can be revised. |
| 10Y–2Y Treasury spread | `ui/dashboard.py`, DGS10−DGS2 | Derived | Useful market descriptor, not by itself a recession probability. |
| Unemployment and initial-claims momentum | `engine/momentum.py`, `app.py`, UNRATE / ICSA | Derived + heuristic | `previous_unemployment` comes from Streamlit **session history**, not a guaranteed previous calendar-month observation. Claims YoY uses a 365-day cutoff for weekly observations, not an exact 52-week pair. |
| Constraint scores (0–8) | `engine/auto_scoring.py`, `config/calibration.py` | Heuristic | Thresholds combine two historical recession episodes, judgment, and policy anchors; no independent predictive calibration established. |
| Fragility scores (0–8) | `engine/fragility.py` | Heuristic | Rule-based VIX, HY, oil, GLD/spot approximation, and TDSP thresholds; missing inputs are handled explicitly in current analysis. |
| Smooth / Turbulence / Iceberg Risk, and stabilization/stress/break | `engine/regime.py`, `ui/dashboard.py` | Heuristic | Labels are conditional rules; not validated state probabilities or NBER economic designations. |
| Scenario range percentages and “confidence” labels | `engine/scenario_probabilities.py`, `engine/scenarios.py`, `engine/triggers.py`, `ui/scenarios_view.py` | Heuristic | Fixed priors, additive shifts and qualitative confidence labels; normalization to 100% does not imply calibration. The display now carries an explicit warning. |
| Historical backtest scenario percentages | `backtesting/data_loader.py`, `backtesting/runner.py` | Experimental heuristics | Historical Baa–10Y spread is multiplied by an **unvalidated factor 3.5** to replace missing HY spread; no verified statistical forecast skill. |
| Recession research model | `forecasting/recession_model.py`, `forecasting/recession_research.py` | Experimental | ALFRED vintage inputs but final USREC labels; target is *any recession month* within H future complete months, **not onset-only**. Twelve-month label availability lag is assumed, not reconstructed. |
| Forecast Validation | `data/storage/forecast_registry.py`, `ui/forecast_history_view.py` | Operational infrastructure | No live forecast issuance or verified outcome ingestion; retrospective experiments must never be backdated into issued forecasts. |
| Generated narratives | `llm/report_generator.py`, `llm/schemas.py` | Interpretation | Prose inherits upstream heuristic and data-quality limitations; external factual assertions require separate validation. |

## Material findings — prioritize by risk

### P0: Avoid misleading probabilities or timing

1. **Scenario probabilities are subjective, not calibrated.** `engine/scenario_probabilities.py` starts from manually specified regime priors (e.g., 50/35/15 in stabilization) and adds score-based percentage-point adjustments. Pie charts and “confidence” labels may appear more precise than their evidence supports. Interim control: explicit UI warning; future work: replace with non-probabilistic scenario labels or independently validate probabilities.
2. **Observation vintage and freshness are not retained in the standard snapshot.** `get_series_latest()`, `get_series_yoy()`, and `load_all_series()` return scalars, not observation date, retrieved-at, release date, revision status, and transform metadata. Thus dashboard metrics can mix dates without visibly indicating staleness.
3. **Unemployment comparison is not necessarily month over month.** `app.py` passes `st.session_state["previous_unemployment"]`, populated by a prior run, into `classify_momentum()`. Two runs after the same data release can produce different labels. This is a run-to-run delta, not an economic time-series delta. Replace with explicit previous published monthly observation.
4. **Research target wording must be precise.** `recession_outcomes()` scores any USREC recession month in the next H *complete* months; it does **not** predict onset. Avoid claiming that a simulated forecast is an actual archived forecast.

### P1: Transformations, backtest comparability, and thresholds

5. **Weekly claims YoY is not standardized.** `YOY_SERIES` includes weekly `ICSA`, but live `get_series_yoy()` selects the most recent point at or before `latest - 365 days`; for weekly Thursday observations this typically selects 53 weeks ago, not 52. The historical `load_dataset()` instead first resamples to month-end and then computes a 12-month percent change. Define a canonical weekly transformation and tests, then keep live and historical methods consistent.
6. **Credit-spread replacement is arbitrary.** `_HY_PROXY_SCALE = 3.5` applied to `BAA-DGS10` in historical backtesting is not the same as an observed HY OAS; report which months used which input and remove proxy-dependent comparisons until justified.
7. **Threshold provenance is mixed.** `config/calibration.py` combines small-sample empirical cutoffs, judgment, policy anchors, and common VIX conventions. Each threshold needs provenance and sensitivity assessment; code comments are not statistical validation.
8. **Source/interpretation risks in market proxies.** GLD × 10 is an approximation of gold spot; rising gold is not exclusively institutional “flight to safety.” Use economically accurate labels and disclose the proxy.

### P2: Research robustness and completeness

9. **Recession study has too few independent episodes.** The completed 2006–2023 quarterly-origin simulation evaluated 42 observations but only two positive target windows, both linked to the 2020 episode. Brier model 0.120622 vs base-rate 0.076008; log loss 0.985758 vs 0.307138. This cannot establish calibration or reliable predictive value. Overlapping outcomes are dependent.
10. **Models and planning implications are not a measured product.** The application can output narrative reports, but it has no independently assessed rubric for timeliness, explanatory accuracy, conflicting-signal handling, or planning relevance. Define a testable end-user task before new features.

## Audit controls and verification

- `tests/test_model_audit_contracts.py` records (a) the current claims transform, (b) missing observation-date metadata, and (c) the weekly YoY mismatch as **expected failures**. Expected failures remain visible in CI; they are *not* test passes or claims of safety.
- No forecast model, scoring threshold, backtesting data, database schema, or prediction record is modified by this audit.
- The disclaimer added to the scenario view is an **interim communication control**, not empirical validation.
- Historical gold, credit-spread, recession labels, and contemporaneous release metadata require a separate source-level audit and explicit, traceable assumptions.

## Decision gates

1. **PR #7:** standardize an `IndicatorObservation` contract: series ID, raw and transformed value, units, observation date, retrieval date, transformation, staleness, and error/missing reason. Correct prior-month momentum and claims YoY; tests must turn expected failures into passing regression checks.
2. **PR #8:** implement Macro Risk Monitor with growth/inflation/labor/credit/financial conditions, changes across 1/3/12 months where meaningful, and historical quantiles; do not invent calibrated scores.
3. **PR #9:** integrate established external indicators only when definitions, horizon, version, update frequency, and data provenance can be shown.
4. **PR #10:** independently assess indicators and alert thresholds on historical point-in-time datasets, report false alarms and lead time; predeclare evaluation measures.
5. **PR #11:** traceable planning-oriented interpretation with balanced implications, caveats, and an explicit human-review boundary.

**Product decision:** pause proprietary recession-probability work; retain research views and forecast registry but do not promote their outputs into the operational Macro Risk Monitor.
