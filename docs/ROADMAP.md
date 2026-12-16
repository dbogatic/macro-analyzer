# Macro Analyzer 2.0 — Product Roadmap

**Updated:** 2026-12-16  
**Strategic shift:** from proprietary recession-prediction engine toward an **auditable macroeconomic intelligence and risk-monitoring application**. See [MODEL_AUDIT.md](MODEL_AUDIT.md) for specific findings.

## Product definition

**Primary user need:** efficiently identify material changes in growth, inflation, labor conditions, credit, and market/financial conditions; distinguish level from momentum, place readings in historical context, reconcile conflicting signals, and translate findings into **neutral, source-linked financial planning considerations**.

**Non-goals for initial release:** guarantee recessions or market returns; manufacture calibrated scenario probabilities from heuristic rules; generate asset allocation recommendations; backdate research outputs as issued forecasts.

## Milestones and acceptance criteria

### M1 — Model and provenance audit (PR #6)

- [x] Inventory current outputs, source mappings, transformations, rules, and caveats.
- [x] Rank evidence and methodological risks.
- [x] Record known data-contract shortcomings as explicit expected-failing tests.
- [x] Label Streamlit scenario ranges as illustrative/non-calibrated.
- [ ] Product validity remains unproven; M1 does not claim to complete economic validation.

### M2 — Trustworthy indicator data layer (proposed PR #7)

- [ ] Every published indicator includes a FRED series ID (or alternate traceable source), units, raw value, transformed value, observation date, retrieval timestamp, and provenance.
- [ ] Explicit missing/stale thresholds by release frequency (daily, weekly, monthly, quarterly); no silently fresh-looking stale numbers.
- [ ] Correct unemployment momentum to compare actual consecutive monthly UNRATE observations, not consecutive application runs.
- [ ] Define and consistently calculate claims YoY using comparable 52-week periods (or explicitly specify an alternative; document seasonal-adjustment choices).
- [ ] Handle revisions and date alignment; unit tests for weekend/holiday and missing observations; no API keys in logs.

### M3 — Macro Risk Monitor minimum useful product (proposed PR #8)

- [ ] Five panels: growth, inflation, labor, credit, financial conditions; each with 1–3 carefully selected indicators.
- [ ] Show latest values **with observation dates**, 3/12-month changes where meaningful, historical percentile or transparent benchmark, and missing/stale flags.
- [ ] A material-changes view ranks changes by a predefined, interpretable rule and exposes underlying values and calculation.
- [ ] Avoid numeric regime confidence or synthetic probabilities without calibration.
- [ ] Works without the LLM; deterministic outputs have tested calculations and human-readable caveats.

### M4 — External benchmark integration (proposed PR #9)

- [ ] Integrate established indicators only with verifiable source, expected update frequency, definitions, and target horizon.
- [ ] Never directly equate SPF probability of negative GDP growth with an NBER recession-onset probability.
- [ ] Surface contradictory signals side by side; no forced consensus or unexplained composite.

### M5 — Historical signal evaluation (proposed PR #10)

- [ ] Predefine historical alerts and compare with verifiable observations available at each date.
- [ ] Report episode-level lead time, false alarms, misses, sample coverage, dependence/overlap, and sensitivity to COVID.
- [ ] Evaluate against naive benchmarks; do not optimize thresholds on the final holdout.
- [ ] Explicitly separate descriptive historical context from reliable forecasting skill.

### M6 — Financial planning use cases and reporting (proposed PR #11)

- [ ] A weekly change digest with observed changes, historical context, and source links.
- [ ] Separate **observation**, **interpretation**, and **potential planning implication** in every narrative.
- [ ] Address liquidity risk, debt-service sensitivity, retirement withdrawal risk, and inflation exposure without client-specific recommendations.
- [ ] Define measurable review rubric: time saved, unsupported statements, reproducibility, and usefulness to a planner.

## Existing components to keep

- FRED and ALFRED loaders, data transforms where correct, test/CI infrastructure.
- Existing Streamlit views, exports, and historical reports while they are explicitly labeled.
- PostgreSQL forecast registry for genuine future issuance events; no simulated historical records.
- Recession Research as an optional **experimental** workspace, not the core product.

## Pull-request discipline

One milestone per PR, additive or narrowly scoped changes, tests and a clear methodological note, CI green before merge. Do not delete research or change PostgreSQL records as part of the product pivot. No live economic claims without observation dates and primary-source verification.
