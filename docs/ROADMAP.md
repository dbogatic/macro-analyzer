# Macro Analyzer development roadmap

Updated December 22, 2026 · [User guide](../README.md) · [Sample report](sample-report.md) · [Model audit](MODEL_AUDIT.md)

The goal is to help a researcher identify what changed, explain competing signals and decide which assumptions deserve a closer look. The milestones below describe proposed work in priority order. They carry no release dates.

## Available today

- **Monitor.** Twenty-three FRED series and two optional researcher indices provide dated readings, three- and twelve-month changes, freshness flags and historical context. Direction and momentum are separate.
- **News review.** A seven-day sample feeds the incident watchlist, event classification and experimental policy screen. Analysts can override a classification with a written rationale.
- **Conditional analysis.** Four directional screens cover strengthening activity, a growth slowdown, energy and inflation pressure, and financial tightening. The rules can return mixed evidence or insufficient data.
- **Reporting.** Users generate short or long Markdown reports on demand. Optional [weekly reports](../README.md#weekly-reports-on-windows) run on Windows with duplicate prevention, retries and sign-in catch-up. AI assistance is optional. The PostgreSQL archive stores evidence and compares indicator readings with the previous saved snapshot.

Historical ranks use published series that can be revised. Saved reports preserve what was available to the app at generation time. Several reports generated from one release provide only one observation of that release.

## Reader briefing

The [three-month briefing](../README.md#reading-the-briefing) now connects six lead indicators with supporting or conflicting observations and possible effects on the economy, markets and household budgets. The dashboard and Markdown reports share a deterministic implementation. The bank survey uses quarterly history. The new indicators also cover real spending, income, payrolls, hours, continuing claims, investment-grade credit, Treasury yields, mortgage rates and inflation compensation.

[Material change checks](../README.md#material-changes-and-follow-up-quarters) cover all 25 series, compare adjacent three-month movements and count historical threshold crossings in two five-year blocks. Each qualifying move has a visible materiality threshold. Historical comparisons include the upper quartile of absolute moves and a test of the earlier cutoff in the later period. Credit, energy and borrowing cost checks trace later observations across completed quarters. These descriptive checks do not estimate causal effects.

## Data quality and integrated assessment

The [economic methodology](ECONOMIC_METHODOLOGY.md) describes the release calendars, FRED vintage checks, survey alignment, historical scale comparisons and nine economic questions. Both report lengths end with a conditional assessment and practical checks. Monetary policy remains unclassified until suitable policy and neutral-rate inputs are available.

## Next development cycle

The [research pilot](ECONOMIC_REASONING.md#what-the-pilot-demonstrated) established a baseline. Removing retrieval from the deterministic labor example changed only the research section. The [labor tests](../tests/test_economic_synthesis.py) cover the revised assessment rules. The [research tests](../tests/test_research_library.py) cover source selection and the simulated model request.

1. **Find and review research.** Start with labor and credit questions the current catalog cannot answer. Record source dates, scope and limitations. Compare indicator matching with keyword search and evaluate PostgreSQL with pgvector if relevant sources remain hard to find.
2. **Test competing explanations.** Build a separate analyst draft that cites supporting and conflicting evidence, names unresolved questions and identifies a release that could change the conclusion. Retain the existing assessment as the fallback.
3. **Measure the contribution of research.** Compare the deterministic baseline with model drafts generated with and without research on identical releases. Publish the comparison against the [proposed acceptance criteria](ECONOMIC_REASONING.md#proposed-acceptance-criteria) before changing the default briefing.

## Historical validation and follow-up

1. **Validate thresholds and transmission periods.** Use release vintages, predefined outcomes, time-ordered holdouts and uncertainty estimates. Assess alternative lags for each channel. Weekly price transmission and quarterly bank surveys require different horizons.
2. **Evaluate the briefing across releases.** Review headline selection during quiet periods, abrupt changes and revisions. Record missed developments, false alarms, reading time and whether readers can reproduce each finding. Document release lags and revision practices before tuning the editorial thresholds.
3. **Distinguish fresh evidence from recurring trends.** Show when a headline first appeared, which observation changed and which checks still await a release. Preserve prior explanations. Separate a revised baseline from a genuinely new observation.
4. **Trace credit pressure further.** Compare the quarterly checks with actual release vintages and evaluate different lag lengths. Identify shared inputs and coverage gaps. Evaluate building permits and delinquencies if they answer separate questions.

## Subsequent milestones

| Milestone | Proposed work | Acceptance criteria |
| --- | --- | --- |
| Hypothesis tracking | Carry an event or hypothesis across reports with dated supporting evidence and invalidation rules. | Distinguish new evidence from repeated articles. Preserve prior judgments and distinguish unresolved questions from failed hypotheses. |
| Historical analogues | Compare similar past episodes and subsequent three-, six- and twelve-month outcomes. | Predefine selection criteria, use release vintages where available, identify revisions and overlapping episodes, and report sample sizes, outcome ranges, misses and false alarms. Withhold conclusions when coverage is inadequate. |
| Planning stress tests | Explore income interruption, inflation, borrowing costs and retirement withdrawals with user-supplied assumptions. | Keep scenario assumptions separate from economic observations. Show sensitivity to changed assumptions and never infer household balances from national data. |

## Research and release standards

- Preserve existing reports, forecast records and [legacy research](LEGACY_ENGINE.md). Never present a retrospective simulation as a forecast issued at the time.
- Keep source observations, rule-based interpretations and AI commentary distinguishable. Validate any proposed probability model separately before publishing probabilities.
- Test deterministic behavior, missing providers and archive access. Keep credentials and private reports out of Git. Require passing CI and update the guide and fictional sample when behavior changes.
