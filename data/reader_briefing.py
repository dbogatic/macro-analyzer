"""Three-month editorial screens shared by the dashboard and both report lengths."""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

from data.trend_analysis import LIMITS, material_changes, multiple
from data.threshold_review import METHODOLOGY, additional_markdown, lead_context


GLOSSARY_MARKDOWN = """| Term | How to read it |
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
| **Energy prices** | USD means U.S. dollars. Oil is priced per barrel (bbl), gasoline per gallon (gal) and natural gas per million British thermal units (MMBtu). WTI is West Texas Intermediate crude oil. |"""


@dataclass(frozen=True)
class Theme:
    code: str
    name: str
    # Each pair gives the interpretation for a higher and a lower reading.
    titles: tuple[str, str]
    economy: tuple[str, str]
    markets: tuple[str, str]
    household: str
    watch: str
    # The first check tests the central question in the takeaway.
    # Sign specifies the expected direction when the lead series rises.
    checks: tuple[tuple[str, str, int], ...]
    aligned: str
    divergent: str
    unresolved: str

    @property
    def threshold(self):
        return LIMITS[self.code]


THEMES = (
    Theme(
        "BAMLH0A0HYM2", "High-yield spread",
        ("Investors demand more yield for credit risk", "The premium for credit risk has narrowed"),
        ("Companies refinancing at a higher premium may defer hiring or investment.",
         "A smaller premium could ease refinancing pressure and help companies fund expansion."),
        ("A wider spread weighs on existing high-yield bond prices if Treasury yields hold steady.",
         "A narrower spread supports existing high-yield bond prices if Treasury yields hold steady."),
        "Check renewal quotes against the rate on debt coming due. Corporate spreads do not set household rates.",
        "Compare the next survey of lending standards with claims and payrolls. The existing survey can predate the market move.",
        (("ICSA", "Initial claims", 1), ("BAMLC0A0CM", "Investment-grade spread", 1),
         ("DRTSCILM", "Net bank tightening", 1), ("PCEC96", "Real spending growth", -1)),
        "Initial unemployment claims also moved {direction}, consistent with the change in credit pressure.",
        "Initial unemployment claims moved {direction}, a conflicting signal about pressure on workers.",
        "Initial claims provide no clear evidence of a corresponding change for workers.",
    ),
    Theme(
        "UNRATE", "Unemployment rate",
        ("Unemployment is higher", "Unemployment is lower"),
        ("A sustained rise could weaken wage income and discretionary spending.",
         "If more people are finding work, paychecks could support consumer spending."),
        ("Companies reliant on discretionary sales could face weaker revenue.",
         "Retailers could benefit if more jobs translate into higher spending."),
        "Compare essential bills with reliable income if one paycheck stops. "
        "Divide accessible cash by any monthly shortfall to estimate months covered.",
        "Check the next payroll and hours figures. Changes in labor force participation can also move unemployment.",
        (("PAYEMS", "Payroll growth", -1), ("CCSA", "Continuing claims", 1),
         ("AWHAETP", "Weekly hours", -1)),
        "Payroll growth reinforces the change in unemployment.",
        "Payroll growth points to a different picture of hiring conditions.",
        "Payroll growth offers no clear confirmation.",
    ),
    Theme(
        "PCEC96", "Real spending growth",
        ("Real consumer spending growth is higher", "Real consumer spending growth is lower"),
        ("Stronger growth can lift demand for goods and services. Check whether real income can sustain it.",
         "Weaker growth could limit sales volumes, especially for discretionary goods."),
        ("Higher volumes could support consumer company earnings if margins hold.",
         "Consumer companies with high fixed costs are more sensitive to a shortfall in sales."),
        "Compare take-home pay with the cost of a consistent basket of essentials. Check whether savings or credit covered any gap.",
        "Compare the next real income and spending releases for the same month. A widening gap calls for a check of saving and borrowing.",
        (("DSPIC96", "Real income growth", 1), ("PAYEMS", "Payroll growth", 1),
         ("INDPRO", "Production growth", 1)),
        "Real income growth moved in the same direction as spending growth.",
        "Real income and spending growth moved in opposite directions.",
        "There is no clear matching shift in real income growth.",
    ),
    Theme(
        "PCEPILFE", "Core inflation",
        ("Core inflation is higher", "Core inflation is lower"),
        ("If prices keep rising faster than pay, purchasing power falls.",
         "If pay growth holds up, lower inflation could help purchasing power. Prices can still rise."),
        ("If investors demand higher yields, existing fixed-rate bond prices could fall.",
         "If required yields fall, existing fixed-rate bond prices could rise."),
        "Check rent, insurance and service renewals against pay increases. Core inflation excludes food and energy.",
        "Check the next core reading against real income growth. Long-term inflation compensation can move differently from current inflation.",
        (("T10YIE", "10-year breakeven", 1),),
        "Long-term market inflation compensation moved in the same direction.",
        "Long-term market inflation compensation moved against the change in core inflation.",
        "Long-term inflation compensation offers no clear confirmation.",
    ),
    Theme(
        "GASREGW", "Regular gasoline",
        ("Gasoline takes a larger share of a fixed budget", "Lower gasoline prices free up cash at the pump"),
        ("At unchanged mileage and fuel economy, drivers have less room for other purchases.",
         "Drivers have more room for other purchases, though they may save the difference."),
        ("Fuel-intensive businesses face pressure on margins if they cannot pass on higher costs.",
         "Lower fuel costs can support transport margins if contracts and hedges allow savings to reach operators."),
        "Multiply the change in your local price by monthly gallons to check your own budget.",
        "Check whether crude prices and the next pump reading agree. Real spending data can show whether broader demand is changing.",
        (("DCOILBRENTEU", "Brent crude", 1),),
        "Crude oil and pump prices moved together.",
        "Crude oil and pump prices moved in opposite directions.",
        "Crude prices offer no clear confirmation of the move at the pump.",
    ),
    Theme(
        "MORTGAGE30US", "30-year fixed mortgage rate",
        ("New mortgages cost more per dollar borrowed", "New mortgages cost less per dollar borrowed"),
        ("Higher payments can price buyers out and reduce demand for housing.",
         "Lower payments can bring buyers back if home prices and incomes allow."),
        ("Homebuilders may face more pressure to offer rate concessions.",
         "Homebuilders may need fewer rate concessions to attract buyers."),
        "Compare actual loan quotes including fees. Existing fixed-rate principal and interest stay the same.",
        "Check the next mortgage quote alongside Treasury yields. The gap can change even when Treasury yields are flat.",
        (("DGS10", "10-year Treasury yield", 1),),
        "The 10-year Treasury yield moved in the same direction as mortgage rates.",
        "Mortgage rates moved against the Treasury yield, so the gap between them changed.",
        "Treasury yields offer no clear explanation of the mortgage rate move.",
    ),
)


def _number(value):
    return isinstance(value, (float, int)) and not isinstance(value, bool) and isfinite(value)


def _usable(row):
    return (row.get("status") == "available" and row.get("observation_date") and row.get("unit")
            and _number(row.get("value")) and _number(row.get("change_3m")))


def _amount(value, unit, *, change=False):
    sign = "+" if change and value > 0 else ""
    if unit == "claims":
        return f"{sign}{value:,.0f} claims"
    if unit.startswith("USD/"):
        return f"{sign}{value:.3f} {unit}"
    if change and unit == "%":
        unit = "pp"
    suffix = "%" if unit == "%" else f" {unit}"
    return f"{sign}{value:.2f}{suffix}"


def _link(label, row):
    url = row.get("source_url") or row.get("url") or ""
    return f"[{label}]({url})" if url.startswith(("https://", "http://")) else label


def _check(row, label, expected):
    if not _usable(row):
        reason = row.get("status", "missing")
        if reason == "available":
            reason = "incomplete comparison"
        return "Missing", f"{label} ({reason})"
    if row.get("series_id") == "DRTSCILM":
        share = row["value"]
        period = (row.get("timing") or {}).get("period", row["observation_date"])
        state = "Flat" if abs(share) <= 5 else "Consistent" if share * expected > 0 else "Contrary"
        return state, f"{_link(label, row)} {share:.2f}% net ({period})"
    if row["series_id"] == "ICSA" and multiple(row["change_3m"], LIMITS["ICSA"]) < 1:
        return "Below threshold", (f"{_link(label, row)} {_amount(row['change_3m'], row['unit'], change=True)} "
                                   f"({row['observation_date']})")
    move = round(row["change_3m"], 2) or 0.0
    state = "Flat" if not move else "Consistent" if move * expected > 0 else "Contrary"
    return state, (f"{_link(label, row)} {_amount(move, row['unit'], change=True)} "
                   f"({row['observation_date']})")


def _payment(rate):
    monthly = rate / 1200
    return 100_000 * monthly / (1 - (1 + monthly) ** -360) if monthly else 100_000 / 360


def _example(code, current, previous):
    if code == "GASREGW":
        difference = (current - previous) * 50
        basis = "At 50 gallons a month, the national price change means"
    elif code == "MORTGAGE30US" and min(current, previous) >= 0:
        difference = _payment(current) - _payment(previous)
        basis = ("For a new 30-year loan of USD 100,000, the change in monthly principal "
                 "and interest alone would be")
    else:
        return ""
    return f"{basis} **USD {abs(difference):,.2f} {'more' if difference > 0 else 'less'} per month**. "


def _finding(theme, data, change):
    row = data[theme.code]
    current, move, unit = row["value"], row["change_3m"], row["unit"]
    previous = current - move
    direction = 1 if move > 0 else -1
    side = 0 if move > 0 else 1
    evidence = (f"{_link(theme.name, row)} moved from {_amount(previous, unit)} to "
                f"**{_amount(current, unit)}** ({_amount(move, unit, change=True)}) "
                f"over three months to {row['observation_date']}. "
                + lead_context(change))
    prior, annual = row.get("prior_change_3m"), row.get("change_12m")
    if _number(prior) and round(prior, 2):
        same = prior * direction > 0
        evidence += (" This continues" if same else " This goes against") + (
            f" the preceding three-month direction ({_amount(prior, unit, change=True)}).")
    if _number(annual) and round(annual, 3 if unit.startswith("USD/") else 2) * direction < 0:
        evidence += f" The reading is still {'higher' if annual > 0 else 'lower'} than a year ago ({_amount(annual, unit, change=True)})."

    if theme.code == "PCEC96":
        level = "above" if current > 0 else "below"
        if round(current, 2):
            evidence += f" Real spending is {abs(current):.2f}% {level} its level a year earlier."
        else:
            evidence += " Real spending is unchanged from a year earlier at the displayed precision."

    checks = {}
    for i, (code, label, sign) in enumerate(theme.checks):
        state, detail = _check(data.get(code, {}), label, direction * sign)
        if i == 0:
            takeaway = {"Consistent": theme.aligned, "Contrary": theme.divergent}.get(state, theme.unresolved)
            if state in ("Consistent", "Contrary"):
                takeaway = takeaway.format(direction="higher" if data[code]["change_3m"] > 0 else "lower")
        checks.setdefault(state, []).append(detail)
    household = _example(theme.code, current, previous)
    if theme.code == "GASREGW" and _number(annual) and round(annual, 3) * direction < 0:
        household += (f"At that usage, fuel still costs USD {abs(annual * 50):.2f} "
                      f"{'more' if annual > 0 else 'less'} per month than a year ago. ")
    return {
        "series_id": theme.code, "name": theme.name, "title": theme.titles[side], "evidence": evidence,
        "takeaway": takeaway, "checks": checks, "economy": theme.economy[side], "markets": theme.markets[side],
        "household": household + theme.household,
        "watch": theme.watch,
    }


def reader_briefing(records: list[dict]) -> dict:
    """Rank by multiples of an editorial threshold. Related signals never add votes."""
    data = {r["series_id"]: r for r in records if r.get("series_id")}
    changes = material_changes(records)
    by_code = {item["series_id"]: item for item in changes}
    candidates, missing = [], []
    for theme in THEMES:
        row = data.get(theme.code, {})
        if not _usable(row):
            missing.append(theme.name)
            continue
        size = by_code[theme.code]["multiple"]
        if size >= 1:
            candidates.append((size, theme))
    candidates.sort(key=lambda item: -item[0])
    selected = [theme for _, theme in candidates[:3]]
    featured = {theme.code for theme in selected}
    additional = [change for change in changes if (change["multiple"] or 0) >= 1
                  and change["series_id"] not in featured]
    return {"changes": changes, "additional": additional, "missing": missing, "qualified": len(candidates),
            "findings": [_finding(theme, data, by_code[theme.code]) for theme in selected]}


def briefing_markdown(briefing: dict) -> str:
    findings = briefing["findings"]
    missing = briefing["missing"]
    if findings:
        intro = "\n".join(f"- **{f['title']}.** {f['takeaway']}" for f in findings)
    elif len(missing) == len(THEMES):
        intro = "Insufficient current observations to assess three-month trends."
    else:
        intro = "No available lead indicator met its three-month threshold. Smaller changes may still matter."
    if missing:
        intro += "\n\nMissing or outdated comparisons include " + ", ".join(name.lower() for name in missing) + "."
    lines = [intro]
    extra = briefing.get("additional", [])
    if extra:
        lines.append(additional_markdown(extra))
    elif findings:
        lines.append(METHODOLOGY)
    for f in findings:
        checks = " · ".join(f"**{state}** — {', '.join(f['checks'][state])}"
                            for state in ("Consistent", "Contrary", "Below threshold", "Flat", "Missing")
                            if state in f["checks"])
        lines.extend([
            f"### {f['name']}", f["evidence"], checks,
            f"- **Economy** — {f['economy']}\n- **Markets** — {f['markets']}\n"
            f"- **Personal finance** — {f['household']}\n- **Watch next** — {f['watch']}",
        ])
    if findings:
        total = briefing["qualified"]
        scope = f"The top three of {total} qualifying lead indicators are" if total > 3 else "Lead indicators are"
        lines.append(f"*{scope} ranked by size relative to each threshold. Bank standards use a ±5% neutral band. "
                     f"Initial claims must move by at least {LIMITS['ICSA']:,}. Other checks compare directions "
                     "at different dates. They cannot establish causation. pp means percentage points.*")
    return "\n\n".join(lines)
