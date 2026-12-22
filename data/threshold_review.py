"""Reader-facing explanations of review cutoffs and historical comparisons."""
from __future__ import annotations

from math import isclose


_NAMES = {
    "OIL_GPR": "Oil disruption news index",
    "AI_GPR": "Geopolitical risk news index",
    "DCOILBRENTEU": "Brent crude oil",
    "DCOILWTICO": "WTI crude oil",
    "BAMLC0A0CM": "Investment-grade corporate spread",
    "BAMLH0A0HYM2": "High-yield corporate spread",
    "DRTSCILM": "Net share of banks tightening business loans",
}


def change_amount(code, value, unit, *, signed=False):
    """Keep signs on observations and use positive magnitudes for both cutoffs."""
    if code in ("BAMLC0A0CM", "BAMLH0A0HYM2"):
        value, unit = value * 100, "bp"
    if unit == "bp" and isclose(value, round(value), abs_tol=1e-8):
        decimals = 0
    else:
        decimals = {"claims": 0, "USD/gal": 3, "USD/MMBtu": 3}.get(unit, 2)
    suffix = {"%": "pp", "index": "index points", "USD/bbl": "USD/barrel"}.get(unit, unit)
    sign = "+" if signed and value > 0 else ""
    return f"{sign}{value:,.{decimals}f} {suffix}"


def _amount(item, value):
    return change_amount(item["series_id"], value, item["unit"])


def _label(item):
    name = _NAMES.get(item["series_id"], item["name"])
    url = item.get("url") or ""
    return f"[{name}]({url})" if url.startswith(("https://", "http://")) else name


def _recent(item):
    return item["history"][-1] if item["history"] else {}


def _history_note(block):
    return f"Only {block['n']}/20 quarters" if block else "History unavailable"


METHODOLOGY = (
    "**Methodology** — The multiple is the absolute three-month change divided by the indicator’s fixed "
    "materiality threshold. At least 75% of past quarterly moves were at or below the 75th percentile "
    "in size. Historical frequency shows how often past moves were at least this large in either "
    "direction. Both measures require at least 16 of 20 quarters over five years. "
    "bp means basis points and pp means percentage points."
)


def _frequency(block):
    if "p75" not in block:
        return _history_note(block)
    hits, n = block["at_least_as_large"], block["n"]
    percent = f"{100 * hits / n:.2f}".rstrip("0").rstrip(".")
    return f"{percent}% ({hits}/{n})"


def lead_context(item):
    recent = _recent(item)
    text = (f"The absolute move was **{item['multiple']:.2f}×** the "
            f"±{_amount(item, item['threshold'])} materiality threshold.")
    if "p75" not in recent:
        return text + " " + _history_note(recent) + ". The historical comparison requires at least 16 quarters."
    cutoff = _amount(item, recent["p75"])
    relation = "exceeded" if recent["above_p75"] else "stayed at or below"
    return (text + f" It {relation} the historical 75th percentile of {cutoff}. "
            f"Moves this large or larger occurred in {_frequency(recent)} of past quarters.")


# Each entry describes the question to check when a related series is flagged.
# No family earns extra weight for multiple observations.
_FAMILIES = (
    ("Oil and disruption coverage", ("DCOILBRENTEU", "DCOILWTICO", "OIL_GPR"), None),
    ("Corporate credit", ("BAMLC0A0CM", "BAMLH0A0HYM2"),
     "Compare borrowing quotes and Treasury yields. A spread measures a premium over a benchmark."),
    ("Household demand", ("DSPIC96", "PCEC96", "INDPRO"),
     "Compare real income with spending growth before drawing conclusions about demand."),
    ("Employment", ("PAYEMS", "AWHAETP", "ICSA", "CCSA", "UNRATE", "SAHMREALTIME"),
     "Check hiring and hours alongside claims to distinguish a temporary change from sustained labor pressure."),
    ("Financing", ("NFCI", "DRTSCILM", "T10Y3M", "DGS10", "MORTGAGE30US"),
     "Check actual lending terms and borrowing demand before inferring a wider change in access to credit."),
    ("Inflation", ("T10YIE", "PCEPILFE"),
     "Compare consumer price releases with market compensation for inflation over a much longer horizon."),
    ("Fuel costs", ("DHHNGSP", "GASREGW"),
     "Check local bills and usage to estimate the change in household costs."),
    ("Geopolitical coverage", ("AI_GPR",),
     "Check independent shipping and production data before inferring a physical disruption."),
    ("Recession nowcast", ("RECRISKUSP50",),
     "The published estimate describes current conditions. Check subsequent employment and output releases."),
)


def _oil_note(items):
    prices = [items[c]["current"] for c in ("DCOILBRENTEU", "DCOILWTICO") if c in items]
    parts = []
    if len(prices) == 2:
        if prices[0] * prices[1] > 0:
            direction = "fell" if prices[0] < 0 else "rose"
            effect = "ease" if prices[0] < 0 else "increase"
            parts.append(f"Brent and WTI both {direction}. This shared move could {effect} pressure on fuel costs.")
        else:
            parts.append("Brent and WTI moved in opposite directions. Check regional supply and transport constraints.")
    if len(prices) == 1 or (len(prices) == 2 and prices[0] * prices[1] > 0):
        parts.append("Check inventories and demand before attributing the price change to supply.")
    if "OIL_GPR" in items:
        direction = "fell" if items["OIL_GPR"]["current"] < 0 else "rose"
        parts.append(f"News coverage of oil disruptions {direction}. Physical supply losses require separate evidence.")
    return " ".join(parts)


def _pattern(item):
    if item["state"] == "Persistent":
        return "Fell again" if item["current"] < 0 else "Rose again"
    if item["state"] == "Changed direction":
        return "Turned lower" if item["current"] < 0 else "Turned higher"
    if item["state"] == "Emerging":
        return "New crossing"
    return "Prior move unavailable"


def additional_markdown(extra):
    """Keep every qualifying series visible, with one interpretation per family."""
    if not extra:
        return ""
    items = {r["series_id"]: r for r in extra}
    groups = [group for group in _FAMILIES if any(code in items for code in group[1])]
    table = ["| Indicator | 3-Month Change | Materiality Threshold | Threshold Multiple | "
             "Historical 75th Percentile | Historical Frequency |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    notes = []
    for name, codes, note in groups:
        for code in codes:
            if code not in items:
                continue
            item = items[code]
            recent = _recent(item)
            amount = change_amount(code, item["current"], item["unit"], signed=True)
            cutoff = _amount(item, recent["p75"]) if "p75" in recent else "—"
            table.append(f"| {_label(item)} · {item['date']} | {amount} · {_pattern(item)} "
                         f"| ±{_amount(item, item['threshold'])} "
                         f"| {item['multiple']:.2f}× | {cutoff} | {_frequency(recent)} |")
        if "BAMLC0A0CM" in codes and "BAMLC0A0CM" in items:
            effect = "raise" if items["BAMLC0A0CM"]["current"] > 0 else "lower"
            note = (f"At unchanged Treasury yields, the investment-grade spread move could {effect} "
                    "refinancing costs even for higher-rated companies. Check actual renewal quotes.")
        notes.append(f"- **{name}** — {note or _oil_note(items)}")
    return "\n\n".join(["### Other moves worth reviewing", "\n".join(table), METHODOLOGY, "\n".join(notes)])


def benchmark_markdown(changes):
    """Check how selective the earlier cutoff was in the subsequent block."""
    lines = []
    for item in changes:
        recent = _recent(item)
        if (item["multiple"] or 0) < 1 or "above_earlier_p75" not in recent:
            continue
        earlier = item["history"][0]
        lines.append(f"| {_label(item)} | {earlier['start']}–{earlier['end']} | "
                     f"{_amount(item, earlier['p75'])} | {recent['start']}–{recent['end']} | "
                     f"{recent['above_earlier_p75']}/{recent['n']} | {_amount(item, recent['p75'])} |")
    if not lines:
        return ""
    return "\n\n".join([
        "### How stable were the historical cutoffs?",
        "For flagged series with sufficient history, the earlier five years set a cutoff. "
        "The next five years show how often absolute moves exceeded it. A changing frequency can reflect "
        "changing volatility. This check does not measure forecasting accuracy.",
        "\n".join(["| Indicator | Earlier period | Earlier cutoff | Later period | Above earlier cutoff | Later cutoff |",
                   "| --- | --- | ---: | --- | ---: | ---: |", *lines]),
    ])
