"""Descriptive context from source series and paired archive snapshots."""
from __future__ import annotations

from collections import Counter
from datetime import date
from math import isclose, isfinite

import pandas as pd

from data.trend_analysis import LIMITS, multiple


WINDOWS = (3, 5, 10, 20)


def historical_context(series: pd.Series, *, quarterly: bool = False) -> dict:
    """Compare the latest transformed reading to prior months or survey quarters.

    Input has already been cleaned and cut off at the requested date.
    Daily and weekly series get one vote per month, even across data gaps.
    """
    if series.empty:
        return {}
    if not series.index.is_monotonic_increasing:
        series = series.sort_index(kind="stable")
    current = float(series.iloc[-1])
    freq, per_year, edge = ("Q", 4, 1) if quarterly else ("M", 12, 3)
    period = series.index[-1].to_period(freq)
    samples = series.groupby(series.index.to_period(freq)).last()
    windows = {}
    for years in WINDOWS:
        size = years * per_year
        baseline = samples.reindex(pd.period_range(period - size, periods=size, freq=freq))
        values = baseline.dropna()
        info = {"quarters" if quarterly else "months": len(values), "expected": size,
                "start": str(period - size), "end": str(period - 1)}
        windows[str(years)] = info
        # Require coverage at both ends as well as across the whole interval.
        if (len(values) < size * 0.90 or baseline.iloc[:edge].isna().all()
                or baseline.iloc[-edge:].isna().all()):
            continue
        less = int((values < current).sum())
        tied = int((values == current).sum())
        info.update(
            percentile=round(100 * (less + tied / 2) / len(values), 1),
            median=float(values.median()), minimum=float(values.min()), maximum=float(values.max()),
        )
    return windows


def _display_move(value):
    """Compare at the two-decimal precision shown for the conditions series."""
    if not _valid_value(value):
        return None
    return round(value, 2) or 0.0


def _momentum(now, prior):
    """Describe both the sign and the pace across consecutive three-month moves."""
    if now is None or prior is None:
        return "Insufficient data"
    if now == 0:
        return "Remained flat" if prior == 0 else "Stabilized"
    if prior == 0:
        return "Began rising" if now > 0 else "Began falling"
    if (now > 0) != (prior > 0):
        return "Turned upward" if now > 0 else "Turned downward"
    verb = "Increasing" if now > 0 else "Declining"
    if now == prior:
        return f"{verb} at a steady pace"
    pace = "faster" if abs(now) > abs(prior) else "more slowly"
    return f"{verb} {pace}"


def economic_conditions(records: list[dict]) -> list[dict]:
    """Keep each domain's level and direction separate. Never pool risk scores."""
    data = {r["series_id"]: r for r in records if r.get("series_id")}
    # The last two fields interpret a higher and lower reading, respectively.
    dimensions = [
        ("Production growth", "INDPRO", "Positive", "Negative",
         "Production growth strengthening", "Production growth weakening"),
        ("Unemployment", "UNRATE", None, None,
         "Labor market weakening", "Labor market improving"),
        ("Core inflation", "PCEPILFE", None, None,
         "Inflation pressure building", "Inflation pressure easing"),
        ("Treasury spread", "T10Y3M", "Positive", "Inverted",
         "Yield curve steepening", "Yield curve flattening"),
        ("Financial conditions", "NFCI", "Tighter than average", "Looser than average",
         "Financial conditions tightening", "Financial conditions easing"),
        ("High-yield credit", "BAMLH0A0HYM2", None, None,
         "Credit spreads widening", "Credit spreads narrowing"),
        ("Energy (Brent)", "DCOILBRENTEU", None, None,
         "Crude input costs rising", "Crude input costs falling"),
        ("Geopolitical coverage", "AI_GPR", None, None,
         "More news attention", "Less news attention"),
    ]
    result = []
    for name, code, positive, negative, up, down in dimensions:
        if code not in data:
            continue
        record = data[code]
        level = "Unavailable"
        change = None
        direction = momentum = implication = "Withheld"
        value = record.get("value")
        if record["status"] == "stale":
            level = "Stale"
        elif record["status"] == "available" and _valid_value(value):
            if positive:
                level = positive if value > 0 else negative if value < 0 else "At zero"
            else:
                level = "Limited history"
                for years in ("10", "5", "3"):
                    rank = record.get("history", {}).get(years, {}).get("percentile")
                    if rank is not None:
                        band = "Lower quarter" if rank < 25 else "Upper quarter" if rank > 75 else "Middle half"
                        level = f"{band} ({years}y)"
                        break
            change = _display_move(record.get("change_3m"))
            momentum = _momentum(change, _display_move(record.get("prior_change_3m")))
            if change is None:
                direction = "Insufficient data"
                implication = "Uncertain"
            elif change == 0:
                direction = "Unchanged"
                implication = "No net change"
            else:
                direction = "Higher" if change > 0 else "Lower"
                implication = up if change > 0 else down
        result.append({
            "dimension": name, "series_id": code, "level": level, "change_3m": change,
            "direction": direction, "momentum": momentum, "implication": implication,
        })
    return result


def _valid_value(value):
    return isinstance(value, (float, int)) and not isinstance(value, bool) and isfinite(value)


def compare_indicators(current: list[dict], previous: dict | None) -> dict:
    """Compare recorded values by stable series ID, never by position or title."""
    if previous is None:
        return {"status": "first"}
    prior = previous["evidence_json"]["indicators"]
    ids = Counter(r.get("series_id") for r in prior)
    old = {r["series_id"]: r for r in prior if r.get("series_id") and ids[r["series_id"]] == 1}
    changes = []
    unchanged = 0
    for row in current:
        code = row.get("series_id")
        before = old.get(code)
        change = {"id": row["id"], "series_id": code, "unit": row.get("unit")}
        if not before:
            change["kind"] = "No unique baseline"
        elif before.get("unit") != row.get("unit"):
            change["kind"] = "Units changed"
        else:
            a, b = before.get("value"), row.get("value")
            old_date, new_date = before.get("observation_date"), row.get("observation_date")
            change.update(previous_date=old_date, current_date=new_date,
                          previous_status=before.get("status"), current_status=row.get("status"))
            if (not _valid_value(a) or not _valid_value(b) or not old_date or not new_date
                    or "unavailable" in (row.get("status"), before.get("status"))):
                change["kind"] = "Missing observation"
            elif date.fromisoformat(new_date) < date.fromisoformat(old_date):
                change["kind"] = "Earlier observation returned"
            else:
                if new_date != old_date:
                    kind = "New observation"
                elif not isclose(a, b, rel_tol=1e-12, abs_tol=1e-12):
                    kind = "Same date, changed value"
                elif (_valid_value(before.get("change_3m")) and _valid_value(row.get("change_3m"))
                      and not isclose(before["change_3m"], row["change_3m"], abs_tol=1e-12, rel_tol=1e-12)):
                    kind = "Same date, changed comparison"
                    change.update(previous_move=before["change_3m"], current_move=row["change_3m"])
                elif before.get("status") != row.get("status"):
                    kind = "Freshness changed"
                else:
                    unchanged += 1
                    continue
                change.update(kind=kind, previous=a, current=b, delta=b-a)
                old_move, new_move = before.get("change_3m"), row.get("change_3m")
                if (code in LIMITS and before.get("status") == row.get("status") == "available"
                        and _valid_value(old_move) and _valid_value(new_move)):
                    limit = LIMITS[code]
                    old_hit = multiple(old_move, limit) >= 1
                    new_hit = multiple(new_move, limit) >= 1
                    if new_hit or old_hit:
                        if new_hit and old_hit:
                            event = "Still meets threshold" if old_move * new_move > 0 else "Material direction changed"
                        else:
                            event = "Newly meets threshold" if new_hit else "Now below threshold"
                        change.update(threshold_event=event, threshold=limit,
                                      previous_move=old_move, current_move=new_move)
        changes.append(change)
    return {"status": "compared", "baseline_id": previous["report_id"],
            "prepared_at_utc": previous["prepared_at_utc"],
            "unchanged": unchanged, "changes": changes}
