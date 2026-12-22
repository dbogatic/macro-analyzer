"""Deterministic economic interpretations with explicit scope and checks."""
from __future__ import annotations

from datetime import date
from math import isfinite

from data.trend_analysis import LIMITS, multiple


def _number(value):
    return isinstance(value, (float, int)) and not isinstance(value, bool) and isfinite(value)


def _available(row):
    return (row.get("status") == "available" and row.get("observation_date")
            and _number(row.get("value")) and _number(row.get("change_3m")))


def _movement(row):
    change = row["change_3m"]
    if multiple(change, LIMITS[row["series_id"]]) < 1:
        return 0
    return 1 if change > 0 else -1


def _period(row):
    return (row.get("timing") or {}).get("period") or row["observation_date"][:7]


def _reference(row):
    return f"{row['series_id']} ({_period(row) if row.get('timing') else row['observation_date']})"


def _recent(row):
    pace = row.get("annualized_3m")
    return f" The latest three months annualize to {pace:.2f}%." if _number(pace) else ""


def _activity(production, spending):
    growth = [round(r["value"], 2) for r in (production, spending)]
    if min(growth) > 0:
        view = "Industrial output and real spending are above year-earlier levels"
    elif max(growth) < 0:
        view = "Industrial output and real spending are below year-earlier levels"
    else:
        view = "Industrial output and real demand give an uneven growth picture"
    evidence = f"Year-over-year growth was {growth[0]:.2f}% for industrial production and {growth[1]:.2f}% for real spending."
    return view, evidence, "Check the next spending and production releases. These two series alone cannot establish GDP growth."


def _labor(jobs, unemployment, claims, hours):
    if jobs["value"] > 0 and unemployment["change_3m"] <= 0 and claims["change_3m"] <= 0:
        view = "Payrolls are up year over year with no rise in claims or unemployment"
    elif _movement(unemployment) > 0 and _movement(claims) > 0:
        view = "Unemployment and new claims point to rising labor pressure"
    else:
        view = "Labor indicators give a mixed signal"
    evidence = (f"Payroll growth {jobs['value']:.2f}% YoY. Over three months unemployment moved "
                f"{unemployment['change_3m']:+.2f} pp, claims {claims['change_3m']:+,.0f} "
                f"and weekly hours {hours['change_3m']:+.2f}.")
    return view, evidence, "Check whether claims and unemployment rise together as hours fall. One weekly reading can be noisy."


def _inflation(core, breakeven):
    view = {1: "Core inflation has risen", -1: "Core inflation has fallen",
            0: "The change in core inflation is below the screen"}[_movement(core)]
    evidence = (f"Core PCE inflation was {core['value']:.2f}% year over year, a {core['change_3m']:+.2f} pp "
                f"change in the rate over three months." + _recent(core) +
                f" Ten-year inflation compensation moved {breakeven['change_3m']:+.2f} pp.")
    return view, evidence, "Compare the next monthly price increases with the months dropping out of the annual rate. Breakevens include risk premiums."


def _demand(spending, income):
    gap = round(spending["value"] - income["value"], 2)
    view = ("Real spending growth exceeds income growth" if gap > 0 else
            "Real income growth exceeds spending growth" if gap < 0 else "Real income and spending growth match")
    evidence = (f"Spending {spending['value']:.3f}% YoY and disposable income {income['value']:.3f}% YoY "
                f"in {_period(spending)}. The gap before rounding is {gap:+.2f} pp.")
    if _number(spending.get("annualized_3m")) and _number(income.get("annualized_3m")):
        evidence += (f" Three-month annualized growth was {spending['annualized_3m']:.2f}% for spending "
                     f"and {income['annualized_3m']:.2f}% for income.")
    return view, evidence, "Check saving rates and consumer credit before attributing a gap to borrowing or drawing down savings."


def _credit(high, grade, survey):
    direction = _movement(high)
    bank = 1 if survey["value"] > 5 else -1 if survey["value"] < -5 else 0
    bond = {1: "High-yield spreads widened", -1: "High-yield spreads narrowed",
            0: "High-yield spread changes remain below threshold"}[direction]
    banks = {1: "banks reported tighter standards", -1: "banks reported easier standards",
             0: "banks reported broadly unchanged standards"}[bank]
    evidence = (f"Three-month changes were {100 * high['change_3m']:+.0f} bp in high yield and "
                f"{100 * grade['change_3m']:+.0f} bp in investment grade. The net share tightening "
                f"large and middle-market business loans was {survey['value']:.1f}% for approximately {_period(survey)}.")
    return (f"{bond} and {banks}", evidence,
            "Separate changes in expected defaults and investor risk appetite. Check the next bank survey and loan demand.")


def _finance(index, mortgage, treasury):
    level = "looser than" if index["value"] < 0 else "tighter than" if index["value"] > 0 else "at"
    view = f"Financial conditions are {level} their historical average"
    evidence = (f"The NFCI stands at {index['value']:.2f} ({index['change_3m']:+.2f} over three months). "
                f"Mortgage rates moved {mortgage['change_3m']:+.2f} pp and ten-year yields {treasury['change_3m']:+.2f} pp.")
    return view, evidence, "Check actual refinancing offers. A broad index can obscure borrower stress and cannot establish systemic stability."


def _energy(brent, gasoline):
    fuel = _movement(gasoline)
    view = {1: "Fuel bills face upward pressure", -1: "Lower pump prices offer near-term relief",
            0: "Pump price changes remain below threshold"}[fuel]
    evidence = (f"Over three months Brent moved {brent['change_3m']:+.2f} USD per barrel and gasoline "
                f"{gasoline['change_3m']:+.3f} USD per gallon.")
    return view, evidence, "Check weekly pump prices and refinery conditions. Oil prices alone cannot distinguish supply shifts from demand changes."


def _geopolitics(general, oil):
    view = {1: "Oil disruption coverage has risen", -1: "Oil disruption coverage has fallen",
            0: "The change in oil disruption coverage is below threshold"}[_movement(oil)]
    evidence = (f"General coverage moved {general['change_3m']:+.1f} index points and "
                f"oil disruption coverage {oil['change_3m']:+.1f} over three months.")
    return view, evidence, "Verify physical disruptions using shipments or production. Both indices draw on related news coverage."


# One observation can inform several questions, but dimensions are never added up.
DIMENSIONS = (
    ("Activity", ("INDPRO", "PCEC96"), _activity),
    ("Labor", ("PAYEMS", "UNRATE", "ICSA", "AWHAETP"), _labor),
    ("Inflation", ("PCEPILFE", "T10YIE"), _inflation),
    ("Household demand", ("PCEC96", "DSPIC96"), _demand),
    ("Credit", ("BAMLH0A0HYM2", "BAMLC0A0CM", "DRTSCILM"), _credit),
    ("Financial conditions", ("NFCI", "MORTGAGE30US", "DGS10"), _finance),
    ("Energy", ("DCOILBRENTEU", "GASREGW"), _energy),
    ("Geopolitical exposure", ("AI_GPR", "OIL_GPR"), _geopolitics),
)


def economic_synthesis(records):
    data = {r["series_id"]: r for r in records if r.get("series_id") and _available(r)}
    dimensions = {}
    for name, codes, interpret in DIMENSIONS:
        missing = [c for c in codes if c not in data]
        rows = [data[c] for c in codes if c in data]
        if name == "Household demand" and not missing and _period(rows[0]) != _period(rows[1]):
            missing = ["matching income and spending months"]
        if missing:
            view, detail, watch = "Insufficient evidence", "Missing or unmatched " + ", ".join(missing), "Recheck after the next release."
        else:
            view, detail, watch = interpret(*rows)
        dimensions[name] = dict(view=view, detail=detail, watch=watch, usable=not missing,
                                sources=[_reference(row) for row in rows])
    dimensions["Monetary policy"] = dict(
        view="Insufficient evidence", detail="The dashboard lacks a policy rate and a defensible neutral-rate estimate.",
        watch="Compare the real policy rate with a range of neutral estimates before assigning a stance.",
        usable=False, sources=[])

    def usable(name):
        return dimensions[name]["usable"]

    headline = []
    if usable("Activity"):
        headline.append(dimensions["Activity"]["view"] + ".")
    if usable("Credit") and usable("Labor") and _movement(data["BAMLH0A0HYM2"]) > 0:
        if data["ICSA"]["change_3m"] < 0 and data["UNRATE"]["change_3m"] <= 0:
            headline.append("Credit markets are pricing more risk, yet initial claims fell and unemployment did not rise "
                            "over three months. The labor data give little sign of a broad rise in layoffs.")
        elif _movement(data["ICSA"]) > 0 and _movement(data["UNRATE"]) > 0:
            headline.append("Wider credit spreads now coincide with rising claims and unemployment, "
                            "raising concern about household income.")
        else:
            headline.append("Credit spreads widened. Labor indicators give a mixed reading on the risk to paychecks.")
    else:
        if usable("Credit"):
            headline.append(dimensions["Credit"]["view"] + ".")
        if usable("Labor"):
            headline.append(dimensions["Labor"]["view"] + ".")
    if usable("Inflation") and _movement(data["PCEPILFE"]):
        headline.append(dimensions["Inflation"]["view"] + f" to {data['PCEPILFE']['value']:.2f}% year over year.")
    if not headline:
        headline.append("The available evidence does not support a broad economic conclusion.")
    evidence = " ".join(headline)

    # Confidence concerns coverage of this description, never forecast accuracy.
    missing = [name for name in ("Activity", "Labor", "Inflation", "Household demand", "Credit") if not usable(name)]
    confidence = ("Limited. Incomplete evidence for " + ", ".join(missing) + "." if missing else
                  "Moderate for current conditions. Releases cover different periods and may be revised.")
    actions = []
    if usable("Credit") and _movement(data["BAMLH0A0HYM2"]):
        actions.append("Compare upcoming refinancing quotes with existing terms. Corporate spreads alone cannot determine your rate.")
    if usable("Household demand") and data["PCEC96"]["value"] > data["DSPIC96"]["value"]:
        actions.append("Compare recurring expenses with take-home pay and check whether cash balances or debt financed any gap.")
    if usable("Labor") and _movement(data["ICSA"]) > 0:
        actions.insert(0, "Estimate how long liquid savings cover essential bills under a temporary loss of pay.")
    if usable("Energy") and _movement(data["GASREGW"]):
        actions.append("Multiply the local price change by monthly gallons before revising the fuel budget.")
    if usable("Inflation") and _movement(data["PCEPILFE"]):
        actions.append("Compare upcoming rent and service renewals with pay changes.")
    if not actions:
        actions.append("Verify release dates and personal exposures before changing budget assumptions.")

    if usable("Labor") and usable("Credit") and _movement(data["BAMLH0A0HYM2"]) > 0:
        watch = ("Rising unemployment and claims alongside tighter bank standards would strengthen the credit warning. "
                 "Narrower spreads and stable hiring would weaken it.")
    else:
        watch = "Check whether payrolls, real spending and real income grow together in the next comparable releases."
    scheduled = sorted({(r["timing"]["due"], r["timing"]["next_period"]) for r in records
                        if (r.get("timing") or {}).get("next_period") and r.get("status") == "available"})
    if scheduled:
        due, period = scheduled[0]
        month = date.fromisoformat(period).strftime("%B %Y")
        watch = f"On {due}, check the scheduled BEA release for {month} income, spending and core prices. " + watch
    return dict(dimensions=dimensions, assessment=evidence, confidence=confidence, actions=actions[:2], watch=watch)


def dimensions_markdown(result):
    lines = ["| Question | Assessment and evidence | What to check |",
             "| --- | --- | --- |"]
    for name, item in result["dimensions"].items():
        sources = ", ".join(item["sources"])
        lines.append(f"| {name} | **{item['view']}**. {item['detail']} {sources} | {item['watch']} |")
    return "\n".join(lines)


def closing_markdown(result):
    return "\n\n".join([
        "## Decisions and next checks",
        f"**Bottom line** — {result['assessment']}",
        f"**Confidence** — {result['confidence']}",
        "\n".join(f"- {action}" for action in result["actions"]),
        f"**Reassess** — {result['watch']}",
    ])
