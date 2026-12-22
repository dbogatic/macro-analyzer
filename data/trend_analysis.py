"""Editorial change screens and dated, descriptive transmission checks."""
from __future__ import annotations

from math import ceil, isfinite
from statistics import median

import pandas as pd

from data.threshold_review import benchmark_markdown


# Absolute changes in native units. Rates and spreads move in percentage points.
LIMITS = {
    "RECRISKUSP50": 2., "INDPRO": 1., "UNRATE": .20, "SAHMREALTIME": .15,
    "ICSA": 20000, "PCEPILFE": .25, "T10Y3M": .50, "NFCI": .20,
    "DCOILWTICO": 10., "DCOILBRENTEU": 10., "DHHNGSP": .75, "GASREGW": .25,
    "BAMLH0A0HYM2": .50, "PCEC96": .50, "DSPIC96": .50, "PAYEMS": .25,
    "CCSA": 100000, "AWHAETP": .20, "DRTSCILM": 5., "BAMLC0A0CM": .15,
    "DGS10": .50, "MORTGAGE30US": .25, "T10YIE": .25, "AI_GPR": 25., "OIL_GPR": 40.,
}


def _valid(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and isfinite(value)


def multiple(move, limit):
    return round(abs(move) / limit, 10)


def _quarter_close(series, quarter, frequency):
    """Use a period label for surveys and require observations near other closes."""
    end = quarter.end_time.normalize()
    i = series.index.searchsorted(end, side="right") - 1
    if i < 0:
        return None
    stamp = series.index[i]
    if stamp.to_period("Q") != quarter:
        return None
    if frequency == "monthly" and stamp.month != end.month:
        return None
    if frequency in ("weekly", "daily") and (end - stamp).days > (7 if frequency == "weekly" else 10):
        return None
    return float(series.iloc[i])


def quarter_history(series, frequency, as_of):
    """Retain only quarterly closes needed for the lag and frequency checks."""
    last = pd.Timestamp(as_of).to_period("Q") - 1
    return {str(q): _quarter_close(series, q, frequency)
            for q in pd.period_range(last - 43, last, freq="Q")}


def _difference(closes, period):
    a, b = closes.get(str(period)), closes.get(str(period - 1))
    return a - b if _valid(a) and _valid(b) else None


def frequency_check(row, limit):
    """Compare two five-year blocks, excluding quarters that touch the current move."""
    closes = row.get("quarter_closes", {})
    if not closes or not row.get("observation_date"):
        return []
    period = (row.get("timing") or {}).get("period") if row.get("series_id") == "DRTSCILM" else None
    last = pd.Period(period or row["observation_date"], freq="Q") - 2
    blocks = []
    for end in (last - 20, last):
        moves = [_difference(closes, end - i) for i in range(20)]
        observed = [move for move in moves if move is not None]
        block = {"start": str(end - 19), "end": str(end), "n": len(observed),
                 "hits": sum(multiple(move, limit) >= 1 for move in observed)}
        if len(observed) >= 16 and _valid(row.get("change_3m")):
            # Compare absolute magnitudes, including ties in the historical count.
            # Use observed order statistics so no synthetic quarter is interpolated.
            sizes = sorted(round(abs(move), 10) for move in observed)
            current = round(abs(row["change_3m"]), 10)
            cutoff = sizes[ceil(0.75 * len(sizes)) - 1]
            block.update(p75=cutoff, above_p75=current > cutoff,
                         at_least_as_large=sum(size >= current for size in sizes))
            if blocks and "p75" in blocks[0]:
                # Freeze the earlier benchmark before checking it in the later period.
                block["above_earlier_p75"] = sum(size > blocks[0]["p75"] for size in sizes)
            typical = median(sizes)
            if typical > 1e-10:
                block["median_abs_move"] = typical
                block["relative_size"] = round(abs(row["change_3m"]) / typical, 2)
        blocks.append(block)
    return blocks


def material_changes(records):
    result = []
    for row in records:
        code = row.get("series_id")
        if code not in LIMITS:
            continue
        limit = LIMITS[code]
        move, prior = row.get("change_3m"), row.get("prior_change_3m")
        state = "Missing"
        valid = (row.get("status") == "available" and row.get("observation_date")
                 and row.get("unit") and _valid(row.get("value")) and _valid(move))
        if row.get("status") == "stale":
            state = "Stale"
        elif valid:
            previous_hit = _valid(prior) and multiple(prior, limit) >= 1
            if multiple(move, limit) >= 1:
                if not _valid(prior):
                    state = "Material, prior unknown"
                elif not previous_hit:
                    state = "Emerging"
                elif move * prior > 0:
                    state = "Persistent"
                else:
                    state = "Changed direction"
            else:
                state = "Fading" if previous_hit else "Below threshold"
        result.append({
            "series_id": code, "unit": row.get("unit"), "date": row.get("observation_date"),
            "name": row.get("label") or row.get("name") or code,
            "url": row.get("source_url") or row.get("url"),
            "threshold": limit, "state": state,
            "multiple": multiple(move, limit) if valid else None,
            "current": move if valid else None, "prior": prior if valid and _valid(prior) else None,
            "history": frequency_check(row, limit) if valid else [],
        })
    return sorted(result, key=lambda item: (-(item["multiple"] if item["multiple"] is not None else -1),
                                             item["series_id"]))


# Signs describe a hypothesized response to a rise in the first series.
CHANNELS = (
    ("Credit and household demand",
     (("BAMLH0A0HYM2", "High-yield spread", 1), ("DRTSCILM", "Bank tightening", 1),
      ("INDPRO", "Production growth", -1), ("PAYEMS", "Payroll growth", -1),
      ("AWHAETP", "Weekly hours", -1), ("ICSA", "Initial claims", 1),
      ("DSPIC96", "Real income growth", -1), ("PCEC96", "Real spending growth", -1)),
     "Narrower spreads may ease refinancing pressure. Check for less tightening, stronger payrolls "
     "and higher real spending growth. Rising claims or further bank tightening would weaken this reading.",
     "A wider spread could constrain business financing, then payrolls and household demand. "
     "Check for tighter standards and weaker pay or spending. Improving labor and demand data challenge that reading."),
    ("Crude oil and household costs",
     (("DCOILBRENTEU", "Brent", 1), ("GASREGW", "Gasoline", 1),
      ("PCEC96", "Real spending growth", -1)),
     "Lower crude prices could ease fuel bills. Higher pump prices would weaken that link. "
     "Stronger real spending growth would be consistent with drivers using the savings elsewhere.",
     "Higher oil costs could reach drivers through gasoline prices and leave less for other purchases. "
     "Falling pump prices weaken that link. Total spending can also reflect changes in income."),
    ("Treasuries and borrowing costs",
     (("DGS10", "10-year yield", 1), ("MORTGAGE30US", "Mortgage rate", 1)),
     "Lower yields can reduce the cost of new mortgages. Rising mortgage rates would challenge that link. "
     "Compare actual loan quotes before changing a housing budget.",
     "Higher yields can raise the cost of new mortgages. A declining mortgage rate would challenge that pattern. "
     "Compare actual loan quotes before changing a housing budget."),
)


def transmission(records):
    data = {r.get("series_id"): r for r in records}
    output = []
    for title, chain, falling, rising in CHANNELS:
        lead = data.get(chain[0][0], {})
        if not lead.get("quarter_closes"):
            continue
        end = pd.Period(max(lead["quarter_closes"]), freq="Q")
        periods = [end - 2, end - 1, end]
        rows = []
        for code, label, sign in chain:
            record = data.get(code, {})
            closes = record.get("quarter_closes", {}) if record.get("status") == "available" else {}
            # The survey's net percentage already describes a change over the quarter.
            survey = code == "DRTSCILM"
            moves = [closes.get(str(q)) if survey else _difference(closes, q) for q in periods]
            rows.append({"code": code, "label": label, "unit": "net %" if survey else record.get("unit"),
                         "sign": sign, "moves": moves})
        # Pick the latest material lead with at least one completed follow-up quarter.
        anchor = next((i for i in (1, 0) if _valid(rows[0]["moves"][i])
                       and multiple(rows[0]["moves"][i], LIMITS[chain[0][0]]) >= 1), None)
        for row in rows:
            states = []
            for i, move in enumerate(row["moves"]):
                if not _valid(move):
                    state = "Missing"
                elif anchor is None or i < anchor:
                    state = ""
                elif row is rows[0]:
                    state = "Lead" if i == anchor else ""
                elif i == anchor:
                    state = ""
                elif row["code"] == "GASREGW" and row is not rows[0]:
                    # Crude can pass through to retail prices within weeks. A later quarter
                    # may already reflect a new oil shock, so it cannot test this link.
                    state = "Context"
                elif row["code"] == "DRTSCILM" and abs(move) <= 5:
                    state = "Small"
                elif multiple(move, LIMITS[row["code"]]) < 1:
                    state = "Small"
                else:
                    state = "Supports" if move * row["sign"] * rows[0]["moves"][anchor] > 0 else "Contradicts"
                states.append(state)
            row["states"] = states
        lead_moves = rows[0]["moves"]
        limit = LIMITS[chain[0][0]]
        pending = _valid(lead_moves[-1]) and multiple(lead_moves[-1], limit) >= 1
        reference = anchor if anchor is not None else 2
        explanation = falling if (lead_moves[reference] or 0) < 0 else rising
        output.append({"title": title, "explanation": explanation, "rows": rows, "pending": pending,
                       "periods": list(map(str, periods)), "anchor": anchor})
    return output


def _display(value, unit, signed=True):
    if value is None:
        return "—"
    decimals = 0 if unit == "claims" else 3 if unit == "USD/gal" else 2
    return f"{value:{'+' if signed else ''},.{decimals}f}"


def changes_markdown(changes):
    lines = ["| Indicator | Observed | Unit | Prior 3M | Latest 3M | Materiality Threshold ± | Pattern | Earlier 5y | Recent 5y | Relative size |",
             "| --- | --- | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |"]
    for row in changes:
        unit = "pp" if row["unit"] == "%" else row["unit"]
        counts = [f"{b['hits']}/{b['n']}" if b["n"] >= 16 else f"Limited ({b['n']}/20)"
                  for b in row["history"]] or ["—", "—"]
        relative = row["history"][-1].get("relative_size") if row["history"] else None
        size = "—" if relative is None else f"{relative:.2f}×"
        lines.append(f"| {row['name']} ({row['series_id']}) | {row['date'] or '—'} | {unit} | "
                     f"{_display(row['prior'], unit)} | {_display(row['current'], unit)} | "
                     f"{_display(row['threshold'], unit, False)} | {row['state']} | {' | '.join(counts)} | {size} |")
    return ("Emerging means the move crossed the limit after a smaller move. Persistent means two qualifying "
            "moves in the same direction. Fading means a move slipped below the limit. These compare adjacent "
            "three-month windows, independent of report dates. The five-year columns count qualifying changes among "
            "observed calendar quarters in two consecutive five-year blocks before the latest window. "
            "Relative size divides this move’s magnitude by the recent median absolute quarterly change. "
            "Revised histories can change these comparisons. These are descriptive measures.\n\n"
            + "\n".join(lines) + "\n\n" + benchmark_markdown(changes)).rstrip()


def transmission_markdown(channels, *, detailed):
    lines = ["Each check starts with the latest qualifying move in the first two completed quarters shown. "
             "Later moves must meet their own thresholds to support or contradict the proposed link. "
             "The current rolling three-month move may differ from these completed quarters. Bank survey rows show net shares for the preceding quarter. Absolute shares up to 5% indicate little change. "
             "Stale series are withheld. Timing cannot prove causation."]
    for channel in channels:
        rows, periods, anchor = channel["rows"], channel["periods"], channel["anchor"]
        lead = rows[0]
        if anchor is None:
            summary = "No qualifying lead with a completed follow-up. Missing inputs may limit this check."
        else:
            direction = "rose" if lead["moves"][anchor] > 0 else "fell"
            summary = f"{lead['label']} {direction} in {periods[anchor]}."
            for i in range(anchor + 1, 3):
                groups = []
                for state, wording in (("Supports", "consistent"), ("Contradicts", "contrary"),
                                       ("Small", "below threshold"), ("Context", "check weekly data"),
                                       ("Missing", "missing")):
                    names = [r["label"].lower() for r in rows[1:] if r["states"][i] == state]
                    if names:
                        groups.append(f"{wording} — {', '.join(names)}")
                summary += f" {periods[i]} " + " · ".join(groups) + "."
        if lead["code"] == "DCOILBRENTEU":
            summary += " Check weekly pump prices for near-term pass-through. A subsequent quarter can include other oil shocks."
        if channel["pending"]:
            latest = "rise" if lead["moves"][-1] > 0 else "fall"
            summary += f" The {periods[-1]} {latest} in {lead['label'].lower()} still awaits a follow-up quarter."
        lines.append(f"**{channel['title']}** — {summary}")
        if detailed:
            if anchor is not None or channel["pending"]:
                lines.append(channel["explanation"])
            table = ["| Indicator | Unit | " + " | ".join(periods) + " |", "| --- | --- | ---: | ---: | ---: |"]
            for row in rows:
                unit = "pp" if row["unit"] == "%" else row["unit"] or "—"
                cells = [f"{_display(move, unit)} {state}".strip()
                         for move, state in zip(row["moves"], row["states"])]
                table.append(f"| {row['label']} ({row['code']}) | {unit} | " + " | ".join(cells) + " |")
            lines.append("\n".join(table))
    return "\n\n".join(lines)
