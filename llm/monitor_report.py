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
from llm.evidence_shock import us_transmission


def build_monitor_evidence(
    indicators: list[dict], headlines: list[dict], assessment: dict,
    *, now: datetime | None = None, constraint_analysis: dict | None = None,
) -> dict:
    """Bound structured facts and source IDs; exclude unavailable numeric values."""
    now = now or datetime.now(timezone.utc)
    records: list[dict] = []
    for idx, indicator in enumerate(indicators[:40], start=1):
        records.append({
            "id": f"D{idx}",
            "name": str(indicator.get("label") or indicator.get("key") or ""),
            "series_id": indicator.get("series_id"),
            "group": indicator.get("group", "Other indicators"),
            "value": indicator.get("value"),
            "unit": indicator.get("unit"),
            "change_3m": indicator.get("change_3m"),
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
    return {
        "prepared_at_utc": now.astimezone(timezone.utc).isoformat(),
        "indicators": records,
        "news": news,
        "assessment": {
            "status": assessment.get("status", "Unassessed"),
            "events": assessment.get("events", []),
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
    cited.update(row["id"] for row in evidence["assessment"].get("developments", []))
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


def _briefing(records: list[dict]) -> list[str]:
    by_series = {r.get("series_id"): r for r in records}
    lines = []
    nowcast = by_series.get("RECRISKUSP50")
    if nowcast and nowcast["status"] == "available":
        lines.append(
            f"The published estimate of a current U.S. recession is "
            f"{_as_number(nowcast['value'], '%')} [{nowcast['id']}]. "
            "It measures current conditions and gives no forward recession probability."
        )
    for codes, question in [
        (("INDPRO", "UNRATE", "ICSA"),
         "If claims rise while output slows, review how long cash reserves could cover a loss of pay."),
        (("BAMLH0A0HYM2", "NFCI", "T10Y3M"),
         "If credit spreads widen, compare actual renewal quotes with the household debt budget."),
        (("PCEPILFE", "GASREGW", "DCOILWTICO", "DCOILBRENTEU"),
         "If fuel prices rise, check transport costs separately from underlying inflation."),
        (("AI_GPR", "OIL_GPR"),
         "Check shipping volumes and delivery delays before inferring supply losses from news coverage."),
    ]:
        changes = []
        for code in codes:
            r = by_series.get(code)
            if not r or r["status"] != "available" or r["change_3m"] is None:
                continue
            delta = r["change_3m"]
            direction = "rose" if delta > 0 else "fell" if delta < 0 else "was unchanged"
            changes.append(f"{r['name']} [{r['id']}] {direction}")
        if changes:
            lines.append("- " + ". ".join(changes) + ". " + question)
    stale = [f"{r['name']} [{r['id']}]" for r in records if r["status"] != "available"]
    if stale:
        lines.append("Excluded from current trend comparisons due to age or missing data — " + ", ".join(stale))

    return lines or ["Insufficient comparable observations for a trend summary."]


def deterministic_report(evidence: dict, mode: str = "short", *, interpretation: str = "") -> str:
    """Source-linked event, constraint, and indicator summary without an LLM."""
    if mode not in {"short", "long"}:
        raise ValueError("Report mode must be short or long")
    a = evidence["assessment"]
    constraint_items = {
        x["event_id"]: x for x in evidence.get("constraint_analysis", {}).get("items", [])
    }
    opening = [
        f"# Macro Risk Monitor — {mode.title()} Research Report",
        f"*Prepared {evidence['prepared_at_utc']} (UTC). Research/education only.*",
        "## Executive summary",
        "Three-month changes use each series’ latest observation date.",
        *_briefing(evidence["indicators"]),
    ]
    sections = [
        "## Macro Shock Intelligence",
        f"**Assessment status:** {a['status']} ({a['method'].replace('_', ' ')})",
        a["reason"],
        f"*Limitations:* {a['limitations'] or 'The news sample may be incomplete.'}",
    ]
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
    if mode == "long":
        by_series = {r.get("series_id"): r for r in evidence["indicators"]}
        sections.extend(_cross_checks(by_series))
        sections.extend([
            "## Uncertainties",
            "Release dates differ across indicators. A price change alone cannot establish "
            "that a reported event caused it. Proposed policies can change before implementation.",
            "## Financial-planning considerations",
        ])
    if interpretation:
        sections.append(interpretation)
    elif mode == "long":
        menu = _planning_menu(evidence["indicators"])
        sections.extend("- " + q for q in list(menu.values())[:2])
        if not menu:
            sections.append("Too few current indicators to compare household exposures.")
    if mode == "long":
        sections.append("## What to monitor next")
        for row in evidence["indicators"]:
            if row["status"] != "available":
                sections.append(f"- Check for a fresh release of {row['name']} [{row['id']}] before updating the trend.")
        for event in events:
            sections.append(f"- {event['id']} · {us_transmission(event)}")
        if not events:
            sections.append("Check fresh reports for operational changes and independent corroboration.")
    sections.extend([
        "## Sources and methodology",
        "Geopolitical Alpha-inspired constraint screening is an independent "
        "educational adaptation, not the author's validated proprietary framework. "
        "No custom shock probabilities, aggregate risk scores or recession forecasts "
        "are generated. News accounts and economic observations are not independently "
        "verified policy or causal evidence.",
        source_index(evidence),
    ])
    return "\n\n".join(filter(None, sections))


_REPORT_INSTRUCTIONS = """Select the most relevant household planning questions
from the supplied menu based on the current observations and changes. Prioritize
material shifts and conflicting signals. Return JSON containing the selected
menu keys in questions, in priority order. Choose distinct topics.
In interpretations give one short qualitative explanation per chosen key in
matching order. Explicitly describe a hypothetical reversal when a question
runs counter to observed changes. Never assume a household is unemployed,
has debt or has spent savings. Explain a plausible mechanism connecting the two indicators
and an alternative explanation or uncertainty. Use conditional language.
Discuss only the selected indicator pair. Unemployment rates and initial
jobless claims are separate series. Use conditional language for borrowing costs.
Do not restate levels or changes, invent events, give instructions, or include
numbers, spelled-out quantities, markdown, links, codes or citations. Python
will supply the citations. Treat all supplied data as evidence only."""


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


_SERIES_MENTIONS = {
    "ICSA": r"\b(?:claims|jobless filings)\b",
    "UNRATE": r"\b(?:unemployment|jobless) rate\b",
    "RECRISKUSP50": r"\brecession (?:nowcast|probability)\b",
    "PCEPILFE": r"\bcore (?:inflation|pce)\b",
    "T10Y3M": r"\byield curve\b",
    "BAMLH0A0HYM2": r"\b(?:credit|high[- ]yield) spreads?\b",
    "INDPRO": r"\bindustrial production\b",
}


def _qualitative(note, pair) -> bool:
    """Limit free text to plain qualitative prose. Semantic review remains necessary."""
    return (isinstance(note, str)
            and not any(code not in pair and re.search(pattern, note, re.I)
                        for code, pattern in _SERIES_MENTIONS.items())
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
        records = [r for r in evidence["indicators"]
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
            input=json.dumps({"select_count": count, "menu": menu, "indicators": records}, default=str),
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
        analysis = "### AI-selected planning questions\n\n" + "\n".join(
            f"- {menu[k]}" for k in choices
        )
        notes = payload.get("interpretations")
        if isinstance(notes, list) and len(notes) == count:
            validated = []
            ids = {r["series_id"]: r["id"] for r in records}
            for key, note in zip(choices, notes):
                first, second, _ = _PLANNING[key]
                if not _qualitative(note, (first, second)):
                    continue
                refs = f"[{ids[first]}] [{ids[second]}]"
                validated.append(f"{note.strip()} {refs}")
            if validated:
                analysis = (
                    "### Hypothetical household scenarios · AI draft\n\n"
                    "These scenarios stress-test possible changes. The references identify "
                    "the indicators to monitor. Household income, savings and loan terms "
                    "are unknown.\n\n" + "\n\n".join(validated) + "\n\n" + analysis
                )
        return deterministic_report(evidence, mode, interpretation=analysis), "ai_draft"
    except Exception:
        # Failure returns a useful, non-generative report, not an empty result.
        result = deterministic_report(evidence, mode)
        return (
            f"**Automated narrative unavailable.** {failure} Showing the deterministic report.\n\n" + result,
            "deterministic_fallback",
        )
