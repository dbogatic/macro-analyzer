"""Planner-oriented short/long reports grounded in supplied source observations.

Published indicators and reported headlines are distinct evidence categories.
The optional LLM produces a *draft*; a deterministic report is always
available without an OpenAI key. No proprietary probabilities are calculated.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import re

from openai import OpenAI

from config.settings import settings
from data.conditional_scenarios import evaluate_scenarios
from data.economic_synthesis import closing_markdown, dimensions_markdown, economic_synthesis
from data.release_context import timing_markdown
from data.research_library import research_markdown, retrieve_research
from data.indicator_context import WINDOWS, economic_conditions
from data.threshold_review import change_amount
from data.trend_analysis import transmission, changes_markdown, transmission_markdown
from data.reader_briefing import GLOSSARY_MARKDOWN, briefing_markdown, reader_briefing
from llm.evidence_shock import us_transmission, with_watchlist


def build_monitor_evidence(
    indicators: list[dict], headlines: list[dict], assessment: dict,
    *, now: datetime | None = None, constraint_analysis: dict | None = None,
) -> dict:
    """Bound structured facts and source IDs; exclude unavailable numeric values."""
    now = now or datetime.now(timezone.utc)
    assessment = with_watchlist(assessment, headlines[:12], now=now)
    records: list[dict] = []
    for idx, indicator in enumerate(indicators[:40], start=1):
        records.append({
            "id": f"D{idx}",
            "name": str(indicator.get("label") or indicator.get("key") or ""),
            "series_id": indicator.get("series_id"),
            "group": indicator.get("group", "Other indicators"),
            "value": indicator.get("value"),
            "unit": indicator.get("unit"),
            "timing": indicator.get("timing", {}),
            "annualized_3m": indicator.get("annualized_3m"),
            "quarter_closes": indicator.get("quarter_closes", {}),
            "history": indicator.get("history", {}),
            "change_3m": indicator.get("change_3m"),
            "prior_change_3m": indicator.get("prior_change_3m"),
            "change_12m": indicator.get("change_12m"),
            "observation_date": indicator.get("observation_date"),
            "status": indicator.get("status"),
            "publisher": indicator.get("publisher", "FRED"),
            "url": indicator.get("source_url"),
            "notes": str(indicator.get("notes") or "")[:300],
        })
    news = [
        {
            "id": h["id"], "title": h["title"],
            "source": h["source"], "published": h["published"],
            "url": h["url"],
        }
        for h in headlines[:12]
    ]
    briefing = reader_briefing(records)
    prepared = now.astimezone(timezone.utc)
    return {
        "prepared_at_utc": prepared.isoformat(),
        "indicators": records,
        "synthesis": economic_synthesis(records),
        "briefing": briefing,
        "research": retrieve_research(briefing, prepared.date()),
        "transmission": transmission(records),
        "origin": "manual",
        "conditions": economic_conditions(records),
        "scenarios": evaluate_scenarios(records),
        "news": news,
        "assessment": {
            "status": assessment.get("status", "Unassessed"),
            "events": assessment.get("events", []),
            "watchlist": assessment["watchlist"],
            "developments": assessment.get("developments", []),
            "method": assessment.get("method", "not_assessed"),
            "reason": assessment.get("reason", ""),
            "limitations": assessment.get("limitations", ""),
        },
        "constraint_analysis": constraint_analysis or {
            "items": [], "limitations": "Constraint analysis was not run.",
            "method": "not_assessed",
        },
    }


def _as_number(value, unit: str | None) -> str:
    if not isinstance(value, (float, int)) or isinstance(value, bool):
        return "n/a"
    if unit == "claims":
        return f"{value:,.0f} claims"
    if unit and unit.startswith("USD/"):
        return f"\u0024{value:,.2f} / {unit[4:]}"
    if unit == "%":
        return f"{value:.2f}%"
    if unit == "pp":
        return f"{value:+.2f} percentage points"
    return f"{value:,.2f} {unit or ''}".strip()


def _change(value, unit: str | None) -> str:
    if not isinstance(value, (float, int)):
        return "n/a"
    if unit == "claims":
        return f"{value:+,.0f} claims"
    if unit and unit.startswith("USD/"):
        return f"{value:+,.2f} USD / {unit[4:]}"
    unit_text = ("percentage points" if unit in ("%", "pp")
                 else ("index points" if unit in ("index", None, "") else unit))
    return f"{value:+,.2f} {unit_text}"


def _safe_link(label: str, url: str | None) -> str:
    """URLs come from the source catalog or validated HTTP(S) articles."""
    if not url or not url.startswith(("https://", "http://")):
        return label
    return f"[{label}]({url})"


def source_index(evidence: dict) -> str:
    lines = ["### Sources", "Economic values are FRED/current-source observations, not vintage replays.",
             "News references are *reported claims*, not independently verified events."]
    for d in evidence["indicators"]:
        lines.append(
            f"- **{d['id']}** {_safe_link(d['name'], d['url'])}"
            f" — {d['publisher']}; observed {d['observation_date'] or 'unknown'},"
            f" status: {d['status']}."
        )
    cited = {ref for event in evidence["assessment"]["events"] for ref in event["evidence_ids"]}
    for group in ("developments", "watchlist"):
        cited.update(row["id"] for row in evidence["assessment"].get(group, []))
    for screen in evidence["constraint_analysis"]["items"]:
        cited.update(screen.get("action_evidence_ids", []))
        cited.update(screen.get("counterevidence_ids", []))
        for constraint in screen.get("constraints", []):
            cited.update(constraint.get("evidence_ids", []))
    for n in evidence["news"]:
        if n["id"] not in cited:
            continue
        lines.append(
            f"- **{n['id']}** {_safe_link(n['title'], n['url'])}"
            f" — {n['source']}, published {n['published']}."
        )
    return "\n".join(lines)


def _cross_checks(by_series: dict) -> list[str]:
    """Compare momentum with levels and longer windows only when supported."""
    current = {
        code: row for code, row in by_series.items()
        if row["status"] == "available" and row["value"] is not None
        and row["change_3m"] is not None
    }
    paragraphs = []

    def cite(*codes):
        return " ".join(f"[{current[code]['id']}]" for code in codes)

    growth, credit = current.get("INDPRO"), current.get("BAMLH0A0HYM2")
    if growth and credit and growth["change_3m"] > 0 and credit["change_3m"] > 0:
        paragraphs.append(
            "Industrial production growth picked up while high-yield spreads widened. "
            "The production reading describes recent activity. The spread measures the extra "
            "yield investors demand on lower-rated corporate debt. Compare upcoming borrowing "
            "quotes with existing terms to see whether this pressure reaches borrowers. "
            + cite("INDPRO", "BAMLH0A0HYM2")
        )
    conditions = current.get("NFCI")
    if conditions and conditions["value"] < 0 and conditions["change_3m"] > 0:
        paragraphs.append(
            "The Chicago Fed index rose but remained below zero. Financial conditions "
            "tightened over three months while remaining looser than their historical average. "
            + cite("NFCI")
        )
    fuels = [code for code in ("DCOILWTICO", "DCOILBRENTEU", "GASREGW")
             if code in current and current[code]["change_3m"] < 0
             and (current[code]["change_12m"] or 0) > 0]
    if len(fuels) == 3:
        paragraphs.append(
            "WTI, Brent and regular gasoline fell over three months but remained above "
            "year-earlier levels. At unchanged fuel consumption, a household would spend "
            "less on gasoline than three months ago and more than a year ago. "
            + cite(*fuels)
        )
    oil = current.get("OIL_GPR")
    if oil and oil["change_3m"] < 0 and (oil["change_12m"] or 0) > 0:
        paragraphs.append(
            "Oil disruption coverage depends on the comparison window. It fell over "
            "three months but rose over a year. The index tracks news attention. Confirm "
            "any physical disruption using shipping or production data. " + cite("OIL_GPR")
        )
    return ["## How the signals fit together", *paragraphs] if paragraphs else []


def _reference_levels(records: list[dict]) -> list[str]:
    by_series = {r.get("series_id"): r for r in records}
    lines = []
    nowcast = by_series.get("RECRISKUSP50")
    if nowcast and nowcast["status"] == "available":
        lines.append(
            f"The published estimate of a current U.S. recession is "
            f"{_as_number(nowcast['value'], '%')} [{nowcast['id']}]. "
            "It measures current conditions and gives no forward recession probability."
        )
    credit = by_series.get("BAMLH0A0HYM2")
    if credit and credit["status"] == "available" and credit.get("value") is not None:
        change = credit.get("change_3m")
        move = ""
        if change is not None and round(100 * change):
            move = (f" It {'widened' if change > 0 else 'narrowed'} by "
                    f"{abs(100 * change):.0f} basis points over three months.")
        for years in ("10", "5", "3"):
            stats = credit.get("history", {}).get(years, {})
            if "median" in stats:
                lines.append(
                    f"The high-yield spread is {credit['value']:.2f} percentage points.{move} "
                    f"Its median over the preceding {years} years was {stats['median']:.2f} "
                    f"percentage points, based on {stats['months']} monthly readings. [{credit['id']}]"
                )
                break
    return ["### Reference levels", *lines] if lines else []


def _comparison_section(comparison: dict) -> list[str]:
    if not comparison:
        return []
    heading = "## Since the previous saved report"
    if comparison["status"] == "first":
        return [heading, "No earlier saved report is available. This report can serve as a baseline once saved."]
    if comparison["status"] != "compared":
        return [heading, "The previous snapshot could not be verified or retrieved. No comparison was made."]
    stamp = comparison["prepared_at_utc"][:19].replace("T", " ")
    lines = [heading, f"Baseline prepared {stamp} UTC (report `{comparison['baseline_id']}`)."]
    count = comparison["unchanged"]
    if not comparison["changes"] and count == 0:
        return lines + ["No current indicator records are available to compare."]
    if not comparison["changes"]:
        lines.append(f"All {count} indicator dates, values and freshness labels are unchanged. "
                     "Repeated snapshots add no new evidence about the direction of the economy.")
        return lines
    lines.append(f"Unchanged readings: {count}. The comparison uses the two saved snapshots only.")
    for change in comparison["changes"]:
        unit = change["unit"]
        line = f"- **{change['series_id']}** [{change['id']}] · {change['kind']}"
        if change.get("previous_date") and change.get("current_date"):
            line += f" · {change['previous_date']} → {change['current_date']}"
        if "delta" in change:
            line += (f" · {_as_number(change['previous'], unit)} → {_as_number(change['current'], unit)}"
                     f" ({_change(change['delta'], unit)})")
        if "previous_move" in change:
            line += (f" · 3M change {_change(change['previous_move'], unit)} → "
                     f"{_change(change['current_move'], unit)}")
            if change.get("threshold_event"):
                limit = change_amount(change["series_id"], change["threshold"], unit)
                line += f" · **{change['threshold_event']}** (three-month materiality threshold ±{limit})"
            if change["kind"] == "Same date, changed comparison":
                line += ". The earlier reference value may have been revised."
        if change.get("previous_status") != change.get("current_status"):
            line += f" · {change['previous_status']} → {change['current_status']}"
        lines.append(line)
    if any(item["kind"] == "Same date, changed value" for item in comparison["changes"]):
        lines.append("A changed value for the same date may reflect a revision or a processing change.")
    return lines


def _historical_sections(evidence: dict, mode: str) -> list[str]:
    data = {item["series_id"]: item for item in evidence["indicators"] if item.get("series_id")}
    sections = []
    if evidence.get("conditions"):
        rows = ["| Indicator | Current | Level | 3M change | Direction | Momentum | Economic implication |",
                "| --- | ---: | --- | ---: | --- | --- | --- |"]
        for condition in evidence["conditions"]:
            item = data[condition["series_id"]]
            value = _as_number(item["value"], item["unit"]).replace("percentage points", "pp")
            change = _change(condition["change_3m"], item["unit"]).replace("percentage points", "pp")
            rows.append(f"| {condition['dimension']} [{item['id']}] | {value} | "
                        f"{condition['level']} | {change} | {condition['direction']} | "
                        f"{condition['momentum']} | {condition['implication']} |")
        sections.extend(["## Economic conditions", "\n".join(rows),
                         "Direction compares the latest reading with three months earlier. Momentum compares "
                         "that move with the preceding three months. Each implication describes one indicator. "
                         "Relative levels use ten years of history, falling back to five or three. "
                         "Changes in rates and spreads use percentage points (pp)."])
    if mode != "long" or not any(item.get("history") for item in data.values()):
        return sections
    rows = ["| Series | 3y rank | 5y rank | 10y rank | 20y rank | 10y median | 10y range |",
            "| --- | ---: | ---: | ---: | ---: | ---: | --- |"]
    for code, item in data.items():
        history = item.get("history", {})
        if item["status"] != "available":
            rows.append(f"| {code} [{item['id']}] | {item['status']} | — | — | — | — | — |")
            continue
        ranks = []
        for years in WINDOWS:
            info = history.get(str(years), {})
            rank = f"{info['percentile']:.1f}" if "percentile" in info else "—"
            count = info.get("quarters", info.get("months", 0))
            ranks.append(f"{rank} ({count}/{info.get('expected', years * 12)})")
        decade = history.get("10", {})
        median = span = "—"
        if "median" in decade:
            median = _as_number(decade["median"], item["unit"])
            span = " to ".join(_as_number(decade[k], item["unit"]) for k in ("minimum", "maximum"))
        rows.append(f"| {code} [{item['id']}] | {' | '.join(ranks)} | {median} | {span} |")
    return sections + ["## Historical context",
        "Percentile ranks compare each latest reading with the last available observation in each "
        "prior month or bank survey quarter, excluding the current period. Parentheses show periods observed versus "
        "expected. A dash indicates insufficient coverage or a withheld reading. Source histories "
        "can be revised. Saved reports do not contribute to these ranks.",
        "\n".join(rows)]


def _scenario_sections(scenarios: list[dict], mode: str) -> list[str]:
    if not scenarios:
        return []
    sections = [
        "## Conditional scenarios",
        "Each test uses three-month changes at the latest available dates. "
        "Confirmation requires all listed directions together. All three moving the "
        "opposite way invalidates the pattern. Flat moves are neutral. "
        "Missing or stale inputs prevent a conclusion. These screens carry no probabilities.",
    ]
    if mode == "short":
        rows = ["| Pattern | Evidence | Observed | Confirm | Invalidate |",
                "| --- | --- | --- | --- | --- |"]
    for case in scenarios:
        observed, confirm, invalidate = [], [], []
        for signal in case["signals"]:
            label = signal["label"]
            ref = f" [{signal['ref']}]" if signal["ref"] else ""
            observed.append(f"{label} {signal['observed']}{ref}")
            confirm.append(f"{label} {signal['expected']}")
            opposite = "lower" if signal["expected"] == "higher" else "higher"
            invalidate.append(f"{label} {opposite}")
        if mode == "short":
            rows.append(f"| {case['name']} | {case['state']} | " +
                        " | ".join(", ".join(group) for group in (observed, confirm, invalidate)) + " |")
        else:
            sections.append(f"### {case['name']} · {case['state']}")
            sections.append("**Observed** — " + ", ".join(observed) + ".")
            sections.append("**Confirm** — " + ", ".join(confirm) + ".")
            sections.append("**Invalidate** — " + ", ".join(invalidate) + ".")
            sections.append(case["mechanism"] + " " + case["check"])
    if mode == "short":
        sections.append("\n".join(rows))
    return sections


def deterministic_report(evidence: dict, mode: str = "short", *, interpretation: str = "") -> str:
    """Source-linked event, constraint, and indicator summary without an LLM."""
    if mode not in {"short", "long"}:
        raise ValueError("Report mode must be short or long")
    a = evidence["assessment"]
    constraint_items = {
        x["event_id"]: x for x in evidence.get("constraint_analysis", {}).get("items", [])
    }
    synthesis = evidence.get("synthesis") or economic_synthesis(evidence["indicators"])
    opening = [
        f"# Macro Risk Monitor — {mode.title()} Research Report",
        f"*Prepared {evidence['prepared_at_utc']} (UTC). Research/education only.* · [Glossary](#glossary)",
        (f"Weekly archive run for {evidence['scheduled_for']}. Data reflect the preparation time."
         if evidence.get("origin") == "weekly" else ""),
        "## Executive summary",
        synthesis["assessment"],
        briefing_markdown(evidence.get("briefing") or reader_briefing(evidence["indicators"])),
        *_reference_levels(evidence["indicators"]),
        *_comparison_section(evidence.get("comparison", {})),
    ]
    if mode == "long":
        opening.extend(["## Economic assessment", dimensions_markdown(synthesis)])
    if evidence.get("research"):
        opening.extend(["## Research context", research_markdown(evidence["research"], short=mode == "short")])
    if evidence.get("transmission"):
        opening.extend(["## How changes spread through the economy",
                        transmission_markdown(evidence["transmission"], detailed=mode == "long")])
    if mode == "long" and evidence.get("briefing", {}).get("changes"):
        opening.extend(["## Material changes across indicators", changes_markdown(evidence["briefing"]["changes"])])
    opening.extend(_historical_sections(evidence, mode))
    sections = [
        "## Macro Shock Intelligence",
        f"**Assessment status:** {a['status']} ({a['method'].replace('_', ' ')})",
        a["reason"],
        f"*Limitations:* {a['limitations'] or 'The news sample may be incomplete.'}",
    ]
    if a.get("watchlist"):
        sections.extend([
            "### Watchlist · unverified incident reports",
            "These claims warrant checks before assigning severity or inferring a U.S. impact.",
        ])
        for story in a["watchlist"]:
            sections.append(f"**{story['channel']}** — {story['title']} [{story['id']}]")
            sections.append(f"{story['pathway']} {story['check']} {story['weaken']}")
    if a.get("developments"):
        sections.append("### Background developments")
        for story in a["developments"]:
            sections.append(f"- {story['title']} [{story['id']}]")
    policy = ["## Policy constraints and possible responses"]
    events = a.get("events", [])
    if not events and a["status"] == "Unassessed":
        sections.append("Event and policy analysis is unavailable. This is not evidence of zero real-world risk.")
    elif not events:
        sections.append(
            "No individually supported macro shocks were classified in this "
            "sample. This is not evidence of zero real-world risk."
        )
    for event in events:
        sections.extend([
            f"### {event['id']}: {event['title']}",
            f"**Type(s):** {', '.join(event['shock_types'])}",
            f"**Severity:** {event['severity']} | "
            f"**Event status:** {event['status']} | "
            f"**Evidence confidence:** {event['confidence']}",
            f"**Potential transmission channels (not observed causation):** "
            f"{', '.join(event['channels']) or 'Unassessed'}",
            f"**Evidence:** {', '.join('['+i+']' for i in event['evidence_ids']) or 'No article evidence (manual judgment)'}",
            f"**Method:** {event['method'].replace('_', ' ')}. {event['reason']}",
            f"*Uncertainty:* {event['limitations']}",
        ])
        if mode == "short":
            sections.append(f"**U.S. transmission checks** — {us_transmission(event)}")
        policy.append(f"### {event['id']} · {event['title']}")
        screen = constraint_items.get(event["id"])
        if event.get("method") == "manual_override":
            policy.append(
                "**Policy constraints:** Unassessed for this user-overridden "
                "event; earlier automated screening cannot verify the override."
            )
        elif not screen or screen["status"] not in ("Preliminary", "Not applicable"):
            why = (screen or {}).get("reason", "No constraint screen available.")
            policy.append(f"**Policy constraints:** Unassessed — {why}")
        elif screen["status"] == "Not applicable":
            policy.append("**Policy constraints:** Not applicable to a documented policymaker action.")
        else:
            policy.extend([
                f"**Policy actor:** {screen['actor']}",
                f"**Reported/proposed action:** {screen['proposed_action']}",
                f"**Action evidence:** {', '.join('['+i+']' for i in screen['action_evidence_ids'])}",
            ])
            for c in screen["constraints"][:2 if mode == "short" else 6]:
                policy.append(
                    f"- **{c['category']} ({c['effect']}; {c['strength']})**: "
                    f"{c['statement']} "
                    f"({', '.join('['+i+']' for i in c['evidence_ids'])}) — "
                    "attributed report, not verified bindingness."
                )
            if mode == "long":
                for item in screen["conditional_outcomes"]:
                    policy.append(f"- Conditional outcome (not forecast): {item}")
                for item in screen["monitoring_triggers"]:
                    policy.append(f"- Observable monitoring trigger: {item}")
                if screen["counterevidence_ids"]:
                    policy.append(
                        "- Counterevidence to review: " +
                        ", ".join("["+i+"]" for i in screen["counterevidence_ids"])
                    )
    shocks = sections
    sections = []
    sections.append("## Observed economic and market data")
    groups = {}
    for record in evidence["indicators"]:
        groups.setdefault(record.get("group", "Other indicators"), []).append(record)
    if mode == "short":
        sections.append("| Indicator | Latest | Change over three months | Status |\n"
                         "| --- | ---: | ---: | --- |")
    for group, records in groups.items():
        if mode == "long":
            heading = {"Financial conditions": "Financial conditions and credit",
                       "Geopolitical risk": "Geopolitical developments"}.get(group, group)
            sections.append(f"### {heading}")
        for item in records:
            if mode == "short":
                sections[-1] += (
                    f"\n| {item['name']} [{item['id']}] | {_as_number(item['value'], item['unit'])} "
                    f"| {_change(item['change_3m'], item['unit'])} | {item['status']} |"
                )
                continue
            sections.append(
                f"- **{item['name']}** [{item['id']}]: "
                f"{_as_number(item['value'], item['unit'])}, "
                f"observed {item['observation_date'] or 'unknown'} "
                f"(**{item['status']}**); 3-month change "
                f"{_change(item['change_3m'], item['unit'])}; 12-month change "
                f"{_change(item['change_12m'], item['unit'])}."
            )
            if item["notes"]:
                sections.append(f"  - Context: {item['notes']}")
    if not evidence["indicators"]:
        sections.append("No economic indicators were available.")
    sections = opening + sections + shocks
    if events:
        sections.extend(policy)
    sections.extend(_scenario_sections(evidence.get("scenarios", []), mode))
    if mode == "long":
        by_series = {r.get("series_id"): r for r in evidence["indicators"]}
        sections.extend(_cross_checks(by_series))
        sections.extend([
            "## Uncertainties",
            "Release dates differ across indicators. A price change alone cannot establish "
            "that a reported event caused it. Proposed policies can change before implementation.",
        ])
    sections.append("## Financial-planning considerations")
    if interpretation:
        sections.append(interpretation)
    else:
        menu = _planning_menu(evidence["indicators"])
        keys = list(menu)[:2 if mode == "long" else 1]
        if keys:
            sections.append("### Planning questions")
            sections.extend("- " + menu[key] for key in keys)
            sections.append(_planning_checks(keys))
        else:
            sections.append("Too few current indicators to compare household exposures.")
    if mode == "long":
        sections.append("## What to monitor next")
        for row in evidence["indicators"]:
            if row["status"] != "available":
                sections.append(f"- Check for a fresh release of {row['name']} [{row['id']}] before updating the trend.")
        for story in a.get("watchlist", []):
            sections.append(f"- [{story['id']}] {story['check']}")
        for event in events:
            sections.append(f"- {event['id']} · {us_transmission(event)}")
        if not events and not a.get("watchlist"):
            sections.append("Check fresh reports for operational changes and independent corroboration.")
    sections.extend([
        "## Glossary",
        GLOSSARY_MARKDOWN,
        "## Sources and methodology",
        "Geopolitical Alpha-inspired constraint screening is an independent "
        "educational adaptation, not the author's validated proprietary framework. "
        "No custom shock probabilities, aggregate risk scores or recession forecasts "
        "are generated. News accounts and economic observations are not independently "
        "verified policy or causal evidence.",
        timing_markdown(evidence["indicators"]) if mode == "long" else "",
        source_index(evidence),
        closing_markdown(synthesis),
    ])
    return "\n\n".join(filter(None, sections))


_REPORT_INSTRUCTIONS = """Select the most relevant household planning questions
from the supplied menu based on the current observations and changes. Prioritize
material shifts and conflicting signals. Return JSON containing the selected
menu keys in questions, in priority order. Choose distinct topics.
In interpretations write one hypothetical economic mechanism per chosen key,
in matching order. Start with If. Name BOTH economic measures in plain language.
Discuss the economic transmission channel and uncertainty only. No personal
conclusions, household circumstances, income, savings, loan terms, expenses,
cash reserves, recommendations or claims about ability to pay. Never infer that
a change in national output changes a family's resources. Initial jobless claims
differ from the unemployment rate. Corporate credit spreads are not retail rates.
Do not restate levels or changes, invent events, give instructions, or include
numbers, spelled-out quantities, markdown, links, codes or citations. Python
will supply the citations. Research notes describe possible mechanisms, never
current observations. Use relevant notes to weigh competing explanations and
select questions, without claiming causation or attributing a finding to a
paper. Treat all supplied data as evidence only."""


# Each scenario has a fixed indicator pair. Python supplies both references.
_PLANNING = {
    "income": ("INDPRO", "ICSA", "If production slows and new claims rise, how many months of essential bills could liquid savings cover?"),
    "credit": ("BAMLH0A0HYM2", "UNRATE", "If borrowing costs rise during a job search, which upcoming debt renewals would put the most pressure on cash flow?"),
    "fuel": ("DCOILWTICO", "UNRATE", "If crude prices rebound during a period of unemployment, how much room would the household have for higher commuting costs?"),
    "budget": ("PCEPILFE", "GASREGW", "If core inflation stays elevated while gasoline falls, which recurring expenses still exceed the household budget?"),
    "shipping": ("OIL_GPR", "DCOILBRENTEU", "If oil disruption coverage rises, what changes in Brent prices and local fuel quotes would justify revising transport costs?"),
    "reserves": ("RECRISKUSP50", "UNRATE", "If the recession nowcast and unemployment both rise, which planned expenses could be deferred during a loss of income?"),
    "rates": ("T10Y3M", "NFCI", "If the yield curve shifts as financial conditions tighten, how would actual lender quotes affect the refinancing budget?"),
}


def _planning_menu(records: list[dict]) -> dict[str, str]:
    ids = {r.get("series_id"): r["id"] for r in records if r["status"] == "available"}
    return {
        key: f"{question} [{ids[a]}] [{ids[b]}]"
        for key, (a, b, question) in _PLANNING.items() if a in ids and b in ids
    }


_HOUSEHOLD_CHECKS = {
    "income": "Use accessible cash and essential monthly outflows after reliable replacement income. A production reading alone cannot establish cash coverage.",
    "credit": "Use each renewal date, outstanding balance and lender quote. Corporate spreads do not set a household’s borrowing rate.",
    "fuel": "Check fuel use, retail prices and actual commuting distance. Crude prices alone cannot establish transport spending.",
    "budget": "Compare recurring transactions and fuel receipts over equivalent periods. A national price index cannot identify which bills changed.",
    "shipping": "Check delivered fuel quotes, inventory buffers and shipping schedules before revising costs.",
    "reserves": "Identify contractual commitments, liquid balances and deferrable expenses before estimating a shortfall.",
    "rates": "Compare current contract terms with actual renewal offers, including fees and reset dates.",
}

# For each selected pair require both subjects. Financial conclusions remain
# in fixed questions and evidence checks, outside free-form model prose.
_SERIES_MENTIONS = {
    "ICSA": r"\b(?:claims|jobless filings)\b",
    "UNRATE": r"\b(?:unemployment(?! claims)|jobless rate|employment)\b",
    "RECRISKUSP50": r"\brecession (?:nowcast|probability|estimate)\b",
    "PCEPILFE": r"\bcore (?:inflation|pce)\b",
    "T10Y3M": r"\b(?:yield curve|treasury spread)\b",
    "NFCI": r"\bfinancial conditions\b",
    "BAMLH0A0HYM2": r"\b(?:credit|high[- ]yield|corporate) spreads?\b",
    "INDPRO": r"\b(?:industrial production|factory output|production growth)\b",
    "DCOILWTICO": r"\b(?:wti|crude|fuel costs)\b",
    "GASREGW": r"\bgasoline\b",
    "DCOILBRENTEU": r"\bbrent\b",
    "OIL_GPR": r"\b(?:oil disruption|geopolitical|shipping) (?:coverage|news|risk)\b",
}
_PERSONAL_CLAIM = re.compile(
    r"\b(?:households?|famil(?:y|ies)|personal|your?|their|savings?|reserves?|"
    r"runway|income|liquid assets|paychecks?|expenses?|bills?|afford\w*|"
    r"repay\w*|debt|loans?|mortgages?|payments?|budget\w*|emergency funds?|"
    r"portfolios?|investments?|should|must|recommend\w*|will|always|certainly)\b", re.I
)


_MECHANISMS = {
    "income": "Factories may cut hours before cutting jobs. A fall in output alone cannot show whether layoffs are spreading.",
    "credit": "Wider corporate spreads may raise financing costs for vulnerable employers. Changes in unemployment help check whether pressure extends to hiring.",
    "fuel": "A crude price increase can reach retail fuel prices with a lag. The unemployment rate provides separate context for labor demand.",
    "budget": "Gasoline can fall even as underlying prices rise. Core inflation excludes direct energy costs.",
    "shipping": "News coverage can jump without a loss of supply. Check physical flows before attributing a move in Brent to a disruption.",
    "reserves": "The nowcast and unemployment may reflect overlapping labor data. Agreement alone is weak evidence of an independent second signal.",
    "rates": "A change in the yield curve can come from either end. Broader financial conditions help distinguish a curve move from widespread tightening.",
}


def _planning_analysis(choices, menu, records, notes=None):
    """Pair each question with a checked explanation and known evidence IDs."""
    ids = {r["series_id"]: r["id"] for r in records}
    valid_shape = isinstance(notes, list) and len(notes) == len(choices)
    lines = ["### AI-selected planning questions"]
    for i, key in enumerate(choices):
        first, second, _ = _PLANNING[key]
        note = notes[i] if valid_shape else None
        if _qualitative(note, (first, second)):
            label = "AI draft for review"
        else:
            label, note = "Standard explanation", _MECHANISMS[key]
        lines.append(f"- {menu[key]}")
        lines.append(f"  - **{label}** — {note.strip()} [{ids[first]}] [{ids[second]}]")
    return "\n".join(lines) + "\n\n" + _planning_checks(choices)


def _planning_checks(keys):
    return "### Inputs to verify\n\n" + "\n".join(
        f"- {_HOUSEHOLD_CHECKS[key]}" for key in keys
    )


def _qualitative(note, pair) -> bool:
    """Limit free text to plain qualitative prose. Semantic review remains necessary."""
    return (isinstance(note, str)
            and not _PERSONAL_CLAIM.search(note)
            and {code for code, pattern in _SERIES_MENTIONS.items()
                 if re.search(pattern, note, re.I)} == set(pair)
            and re.search(r"\b(?:may|might|could|if|would|can)\b", note, re.I) is not None
            and bool(re.fullmatch(r"[A-Za-z ,.’'—-]{35,550}", note))
            and not re.search(r"\b(?:percent|percentage|points?|zero|one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|million|billion|buy|sell|guaranteed)\b|[a-z]\.[a-z]", note, re.I))


def create_monitor_report(
    evidence: dict, *, mode: str, use_ai: bool = True, client=None,
) -> tuple[str, str]:
    """Return (report markdown, method). Never leak API errors or invent a fallback.

    The deterministic fallback is fully source-linked; AI drafts are labeled
    and remain subject to human fact checking.
    """
    if mode not in {"short", "long"}:
        raise ValueError("Report mode must be short or long")
    if not use_ai or (client is None and not settings.openai_api_key):
        return deterministic_report(evidence, mode), "deterministic"

    failure = "Could not initialize the planning question provider."
    try:
        connection = client if client is not None else OpenAI(api_key=settings.openai_api_key)
        records = [{k: v for k, v in r.items() if k not in ("history", "quarter_closes", "timing")} for r in evidence["indicators"]
                   if r["status"] == "available" and r.get("series_id")]
        menu = _planning_menu(records)
        count = 1 if mode == "short" else 2
        if len(menu) < count:
            failure = "Too few current indicator pairs for planning questions."
            raise ValueError(failure)
        failure = "The planning question provider request failed."
        response = connection.responses.create(
            model="gpt-4o-mini",
            instructions=_REPORT_INSTRUCTIONS,
            input=json.dumps({
                "select_count": count, "menu": menu, "indicators": records,
                "pairs": {key: _PLANNING[key][:2] for key in menu},
                "research": evidence.get("research", [])[:2 if mode == "short" else 4],
            }, default=str),
            text={"format": {
                "type": "json_schema", "name": "planning_questions", "strict": True,
                "schema": {
                    "type": "object", "additionalProperties": False, "required": ["questions", "interpretations"],
                    "properties": {"questions": {
                        "type": "array", "minItems": count, "maxItems": count,
                        "items": {"type": "string", "enum": list(menu)},
                    }, "interpretations": {
                        "type": "array", "minItems": count, "maxItems": count,
                        "items": {"type": "string"},
                    }},
                },
            }},
        )
        failure = "The provider returned missing or malformed planning questions."
        payload = json.loads(response.output_text)
        choices = payload["questions"]
        if (not isinstance(choices, list) or len(choices) != count or
                any(not isinstance(k, str) or k not in menu for k in choices) or
                len(set(choices)) != count):
            failure = "Missing monitoring questions or invalid selection."
            raise ValueError(failure)
        analysis = _planning_analysis(choices, menu, records, payload.get("interpretations"))
        return deterministic_report(evidence, mode, interpretation=analysis), "ai_draft"
    except Exception:
        # Failure returns a useful, non-generative report, not an empty result.
        result = deterministic_report(evidence, mode)
        return (
            f"**Automated narrative unavailable.** {failure} Showing the deterministic report.\n\n" + result,
            "deterministic_fallback",
        )
