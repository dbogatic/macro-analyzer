# How research informs the economic briefing

[Reader guide](../README.md) · [Current methodology](ECONOMIC_METHODOLOGY.md) · [Roadmap](ROADMAP.md#next-development-cycle) · [Sample report](sample-report.md#research-context)

**Status as of December 22, 2026 — Research pilot.** The report can show readers relevant studies. Python still determines the economic assessment and closing actions from the indicator data. The next experiment will test whether using research to compare explanations helps readers decide what to check next.

## What runs today

| Step | What the application does | Where to verify it |
| --- | --- | --- |
| Measure changes | Applies series-specific thresholds and checks whether observations are usable. | [Trend analysis](../data/trend_analysis.py) |
| Assess conditions | Combines readings into an executive assessment, separates coverage from interpretation and selects up to two practical checks. | [Economic synthesis](../data/economic_synthesis.py) |
| Retrieve research | Matches material moves to 13 curated notes by series ID. Excludes studies published on or after the UTC preparation date. | [Catalog](../data/research_library.py) and [selection rules](ECONOMIC_METHODOLOGY.md#research-context) |
| Prepare the report | Shows up to two notes in a short report or four in a long report. The optional interactive model receives the same selection for planning questions and possible mechanisms. | [Report generator](../llm/monitor_report.py) |
| Preserve the evidence | The optional PostgreSQL archive saves the report and evidence snapshot, including research notes and matching observation dates. Scheduled weekly reports run with AI disabled. | [Archive](../data/storage/research_reports.py) and [weekly job](../scripts/weekly_report.py) |

The catalog runs locally. Source links let readers inspect the publications. The application does not search the web for new studies at report time.

## What the pilot demonstrated

We generated both report lengths twice using the same [synthetic labor case](../tests/test_research_library.py), a fixed preparation time of December 22, 2026 at noon UTC, no news and AI disabled. One run used normal retrieval. The other returned an empty research list.

**Only the Research context section changed.** Both versions produced identical executive assessments, actions and reassessment criteria. The labor warning came from the revised Python rules. This comparison establishes a baseline for testing retrieval. It says nothing about the quality of a live model’s reasoning.

### A worked example

In the simulation, payrolls were down 1.5% year over year. Over three months, weekly hours fell by 0.9, continuing claims rose by 400,000 and initial claims fell by 17,000. That last change was below the 20,000 review threshold.

| Possible explanation | Evidence to consider | What would change the assessment |
| --- | --- | --- |
| Job seekers are taking longer to find work | Continuing claims increased without a material increase in new filings. | A lower share of unemployed people finding work would support this explanation. Stable or improving job finding would weaken it. |
| Employers are cutting jobs | Falling payrolls and shorter hours warrant a check. New claims provide little support for a surge in layoffs. | Compare hires and layoffs separately in the next job turnover release. Lower hiring with stable layoffs would weaken the layoff explanation. |

The current inputs cannot distinguish these explanations. The [San Francisco Fed study of job finding](https://www.frbsf.org/research-and-insights/publications/economic-letter/2025/04/assessing-recent-rise-in-unemployment/) explains the mechanism. The [BLS definitions of hires and separations](https://www.bls.gov/jlt/jltfaq.htm) identify what to check. Neither source establishes what happened in the simulated period.

## Proposed implementation

1. **Improve research coverage.** Review gaps in the labor and credit examples first. Use research indexes such as [Fed in Print](https://fedinprint.org/) to find candidate papers. Record authors, publication dates, permanent links, scope, limitations and reuse permissions. Review original summaries before adding them to the catalog.
2. **Test retrieval methods.** Compare the current series matches with keyword search on a fixed set of questions. Evaluate PostgreSQL with pgvector if searches miss relevant work that uses different terminology. Retain the publication cutoff and record the exact source versions used. The current pilot requires no database migration.
3. **Compare explanations.** Give the model dated observations, calculation results and approved notes. For each plausible explanation, request supporting and conflicting observation IDs, a research reference for the mechanism, missing evidence and a check that could weaken the explanation. Allow an unresolved result.
4. **Check the draft.** Python verifies IDs, dates, units and figures against the saved evidence. Reviewers check that each source supports the interpretation. Retain the deterministic report if the provider fails or the draft fails validation. Keep the proposed analysis separate during evaluation.
5. **Write the decision summary.** State the most consequential change, the strongest competing explanation, potential effects on the economy, markets and households, and the next release that could change the view. Tie personal checks to explicit assumptions. Preserve the evidence and explanation for comparison after the next release.

## Proposed acceptance criteria

Before changing the default assessment, compare three versions on the same releases. Use the current deterministic report as the baseline. Run the proposed analyst twice with the same model, prompt and observations, once with research and once without. This isolates the contribution of retrieval from the effect of adding a model.

| Check | Evidence required for release |
| --- | --- |
| Accuracy | Every reported number and observation ID traces to the input snapshot. Reviewers can verify each cited mechanism. Reject invented citations, unsupported causal claims and future evidence. |
| Conflicting signals | Test the labor case above, a reversal, a small weekly move, a missing release and opposing credit spreads. The briefing identifies meaningful disagreement and explains which missing observation would resolve it. |
| Added value | Before scoring, define the cases and review rubric. Have reviewers compare unlabeled drafts for factual support, missed contradictions and useful follow-up checks. Report wins, ties, losses and errors. Require improvement over both alternatives without a decline in factual accuracy. |
| Historical integrity | Reserve later releases for evaluation. Use data vintages and publications available at each cutoff. Label cases with unavailable vintages separately and exclude them from claims about historical performance. |
| Reliability | Verify both lengths, offline generation, provider failure, weekly generation and reopening saved reports. Run the regression suite and CI. Preserve existing archive entries. |

The [labor tests](../tests/test_economic_synthesis.py) and [research tests](../tests/test_research_library.py) cover the current rules, retrieval and simulated provider behavior. Live model comparisons and historical evaluation remain open.
