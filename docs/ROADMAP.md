# Macro Analyzer development roadmap

Updated December 21, 2026 · [User guide](../README.md) · [Sample report](sample-report.md) · [Model audit](MODEL_AUDIT.md)

The goal is to help a researcher identify what changed, explain competing signals and decide which assumptions deserve a closer look. The milestones below describe proposed work in priority order. They carry no release dates.

## Available today

- **Monitor.** Thirteen FRED series and two optional researcher indices provide dated readings, three- and twelve-month changes, freshness flags and historical context. Direction and momentum are separate.
- **News review.** A seven-day sample feeds the incident watchlist, event classification and experimental policy screen. Analysts can override a classification with a written rationale.
- **Conditional analysis.** Four directional screens cover strengthening activity, a growth slowdown, energy and inflation pressure, and financial tightening. The rules can return mixed evidence or insufficient data.
- **Reporting.** Users generate short or long Markdown reports on demand. AI assistance is optional. The PostgreSQL archive stores evidence and compares indicator readings with the previous saved snapshot.

Historical ranks use published series that can be revised. Saved reports preserve what was available to the app at generation time. Several reports generated from one release provide only one observation of that release.

## Next development cycle

### 1. Broaden economic coverage

Prioritize real consumption, real disposable income, payrolls, continuing claims, average weekly hours and bank lending standards. Evaluate building permits, investment-grade spreads, delinquencies and inflation expectations for additional coverage. Aim for about 25 indicators, keeping only series that answer a distinct question.

Acceptance criteria

- Document the publisher, series identifier, units, transformation, frequency, release lag, seasonal adjustment and revision policy for every addition.
- Test missing months, quarterly releases, delayed observations and revised values. Distinguish observation dates from release and retrieval dates.
- Show which indicators share underlying data and avoid counting correlated readings as independent confirmations.

### 2. Identify material changes and trace transmission

Start with the question “Has credit pressure reached employers and households?” Compare spreads, bank lending standards, production, hiring, claims and consumption. Extend the same approach to energy costs and inflation.

Acceptance criteria

- Define a material change for each series in its own units. Expose the comparison window, raw readings and rule behind every flag.
- Distinguish a new observation, a revised value, a data gap and a repeat snapshot. Explain what happens when there is no baseline.
- Mark each proposed link as supported, contradicted or missing evidence. State what would change the assessment and avoid inferring causation from timing alone.

### 3. Redesign the executive briefing

Lead with up to three developments that meet the materiality rules. Put the evidence, counterevidence and next observable check beside each finding. Keep the complete indicator table accessible.

Acceptance criteria

- Show the same findings in Streamlit and Markdown, with source links and dates.
- Say when no material update is supported. Never manufacture a headline to fill a slot.
- Evaluate review time, factual errors and whether a reader can reproduce the conclusions without AI access.

## Subsequent milestones

| Milestone | Proposed work | Acceptance criteria |
| --- | --- | --- |
| Weekly reporting | Run the same reporting logic without an open browser. Start with Friday at 5 PM Chicago time as a configurable schedule. | Handle daylight saving time, missed runs, retries, duplicate prevention and provider failures. Keep manual runs available and record how each report was initiated. |
| Hypothesis tracking | Carry an event or hypothesis across reports with dated supporting evidence and invalidation rules. | Distinguish new evidence from repeated articles. Preserve prior judgments and distinguish unresolved questions from failed hypotheses. |
| Historical analogues | Compare similar past episodes and subsequent three-, six- and twelve-month outcomes. | Predefine selection criteria, use release vintages where available, identify revisions and overlapping episodes, and report sample sizes, outcome ranges, misses and false alarms. Withhold conclusions when coverage is inadequate. |
| Planning stress tests | Explore income interruption, inflation, borrowing costs and retirement withdrawals with user-supplied assumptions. | Keep scenario assumptions separate from economic observations. Show sensitivity to changed assumptions and never infer household balances from national data. |

## Research and release standards

- Preserve existing reports, forecast records and [legacy research](LEGACY_ENGINE.md). Never present a retrospective simulation as a forecast issued at the time.
- Keep source observations, rule-based interpretations and AI commentary distinguishable. Validate any proposed probability model separately before publishing probabilities.
- Test deterministic behavior, missing providers and archive access. Keep credentials and private reports out of Git. Require passing CI and update the guide and fictional sample when behavior changes.
