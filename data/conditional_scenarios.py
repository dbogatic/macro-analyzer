"""Observable economic patterns, independent of model judgments and news."""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Scenario:
    name: str
    # Conditions are (series, label, expected direction).
    tests: tuple[tuple[str, str, int], ...]
    mechanism: str
    check: str


_OUTPUT = ("INDPRO", "Production growth")
_CLAIMS = ("ICSA", "Initial claims")
_CREDIT = ("BAMLH0A0HYM2", "High-yield spread")

SCENARIOS = (
    Scenario(
        "Strengthening activity",
        ((*_OUTPUT, 1), (*_CLAIMS, -1), (*_CREDIT, -1)),
        "Improving output growth and fewer claims could support demand if credit pressure also eases.",
        "Check actual hours and pay before revising income assumptions.",
    ),
    Scenario(
        "Growth slowdown",
        ((*_OUTPUT, -1), (*_CLAIMS, 1), ("UNRATE", "Unemployment rate", 1)),
        "Weaker production and labor readings could signal greater risk of income interruptions.",
        "Compare accessible cash with essential expenses under a temporary loss of pay.",
    ),
    Scenario(
        "Energy and inflation pressure",
        (("DCOILBRENTEU", "Brent", 1), ("PCEPILFE", "Core inflation", 1), (*_OUTPUT, -1)),
        "Fuel costs could strain budgets while growth slows. Core inflation excludes direct energy costs.",
        "Separate fuel spending from other recurring bills and check supplier quotes.",
    ),
    Scenario(
        "Financial tightening",
        ((*_CREDIT, 1), ("NFCI", "Financial conditions index", 1), (*_CLAIMS, 1)),
        "Tighter credit alongside rising claims could complicate refinancing.",
        "Check loan reset dates and actual lender offers against an income interruption.",
    ),
)


def evaluate_scenarios(records: list[dict]) -> list[dict]:
    """Compare signs at display precision. Flat changes are neutral."""
    by_code = {r.get("series_id"): r for r in records}
    result = []
    for scenario in SCENARIOS:
        signals = []
        for code, label, sign in scenario.tests:
            row = by_code.get(code, {})
            value = row.get("change_3m")
            status = row.get("status", "missing")
            usable = (status == "available" and isinstance(value, (float, int))
                      and not isinstance(value, bool) and isfinite(value))
            move = round(value, 2) if usable else None
            if move is None:
                observed = status if status != "available" else "comparison missing"
                relation = "missing"
            else:
                observed = "higher" if move > 0 else "lower" if move < 0 else "flat"
                relation = "supports" if move * sign > 0 else "opposes" if move else "neutral"
            signals.append(dict(series_id=code, ref=row.get("id"), label=label,
                                expected="higher" if sign > 0 else "lower",
                                observed=observed, relation=relation))
        relations = {s["relation"] for s in signals}
        if "missing" in relations:
            state = "Insufficient data"
        elif relations == {"supports"}:
            state = "All conditions met"
        elif relations == {"opposes"}:
            state = "Opposite pattern"
        elif "supports" in relations and "opposes" in relations:
            state = "Mixed evidence"
        else:
            state = "Inconclusive"
        result.append(dict(name=scenario.name, state=state, signals=signals,
                           mechanism=scenario.mechanism, check=scenario.check))
    return result
