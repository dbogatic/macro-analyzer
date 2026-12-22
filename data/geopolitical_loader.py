"""Optional external geopolitical-risk index from the researchers' own release.

The Iacoviello–Tong (2026) AI-GPR dataset is NOT a FRED series. Published
AI-GPR is a newspaper-based index, not a calibrated probability of conflict.
The downloaded CSV is schema-validated; unknown layouts stay unavailable.
No key is needed; request failures do not interrupt the FRED monitor.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from io import StringIO
import re

import pandas as pd
import requests

from data.monitor_indicators import IndicatorSpec, make_snapshot

AI_GPR_PAGE = "https://www.matteoiacoviello.com/ai_gpr.html"
AI_GPR_CSV = "https://www.matteoiacoviello.com/ai_gpr_files/ai_gpr_data_monthly.csv"
GPR_PUBLISHER = "Iacoviello & Tong (2026), researcher-hosted AI-GPR"

# Explicit aliases accommodate capitalization and punctuation differences in
# releases. Never guess a column by position or substitute one risk definition
# for another when an expected column is missing.
GPR_SERIES: tuple[tuple[str, str, tuple[str, ...], str], ...] = (
    (
        "ai_gpr", "AI Geopolitical Risk Index",
        ("GPR_AI", "AI_GPR", "AI-GPR"),
        "Monthly news-based AI-GPR index; mean 100 over 1985–2019. "
        "Captures geopolitical coverage, not the probability of a geopolitical "
        "event. Not a Federal Reserve economic forecast.",
    ),
    (
        "oil_gpr", "Geopolitical Oil Disruption Risk (news index)",
        ("GPR_OIL", "OIL_GPR", "OILGPR", "GPR_AI_OIL", "OIL_GPR_AI"),
        "Researcher-classified geopolitical threats or acts related to oil "
        "supply disruptions in newspaper coverage. It is an index, not "
        "a realized oil-supply loss or a probability.",
    ),
)


def _spec(key: str, label: str, notes: str) -> IndicatorSpec:
    return IndicatorSpec(
        key=key, label=label, series_id=key.upper(), group="Geopolitical risk",
        unit="index", frequency="monthly", max_age_days=105, notes=notes,
        publisher=GPR_PUBLISHER, source_url_override=AI_GPR_PAGE,
    )


def _canonical(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def _find_col(columns: pd.Index, candidates: tuple[str, ...]) -> str | None:
    lookup = {_canonical(col): str(col) for col in columns}
    for candidate in candidates:
        if _canonical(candidate) in lookup:
            return lookup[_canonical(candidate)]
    return None


def _parse_monthly_dates(frame: pd.DataFrame) -> pd.Series:
    """Recognize explicit year+month, YYYYMM, YYYY-MM, Stata YYYYmM or ISO dates."""
    cols = frame.columns
    ycol = _find_col(cols, ("year", "yr"))
    mcol = _find_col(cols, ("month", "mo"))
    if ycol and mcol:
        # Two explicit numeric columns, not a single 'month' date string.
        yr = pd.to_numeric(frame[ycol], errors="coerce")
        mo = pd.to_numeric(frame[mcol], errors="coerce")
        if yr.between(1900, 2200).all() and mo.between(1, 12).all():
            return pd.to_datetime({"year": yr, "month": mo, "day": 1}, errors="coerce")

    date_col = _find_col(cols, ("date", "month", "yearmonth", "year_month", "time", "period"))
    if date_col is None:
        raise ValueError("Geopolitical CSV has no recognized date field")

    raw = frame[date_col].astype("string").str.strip()
    # CSV sometimes stores 202601 or 2026m01 rather than ISO formatted dates.
    text = raw.str.replace(r"^(\d{4})[mM](\d{1,2})$", r"\1-\2", regex=True)
    text = text.str.replace(r"^(\d{4})(\d{2})$", r"\1-\2", regex=True)
    return pd.to_datetime(text, errors="coerce", format="mixed")


def parse_ai_gpr_csv(csv_text: str) -> tuple[dict[str, pd.Series], dict[str, str]]:
    """Parse available published AI-GPR components; reject unverified schemas."""
    frame = pd.read_csv(StringIO(csv_text))
    if frame.empty:
        raise ValueError("AI-GPR source contains no rows")
    dates = _parse_monthly_dates(frame)
    if dates.notna().sum() == 0:
        raise ValueError("AI-GPR contains no parseable dates")

    series_map: dict[str, pd.Series] = {}
    errors: dict[str, str] = {}
    for key, _label, aliases, _notes in GPR_SERIES:
        col = _find_col(frame.columns, aliases)
        if col is None:
            errors[key] = "Published data column not recognized; no estimate substituted"
            continue
        values = pd.to_numeric(frame[col], errors="coerce")
        valid = dates.notna() & values.notna()
        series = pd.Series(
            values.loc[valid].to_numpy(dtype=float),
            index=pd.DatetimeIndex(dates.loc[valid]),
            dtype=float,
        ).sort_index()
        series_map[key] = series[~series.index.duplicated(keep="last")]
    return series_map, errors


def fetch_geopolitical_snapshots(
    as_of: date | None = None, *,
    csv_text: str | None = None,
) -> list[dict]:
    """Load independent researchers' CSV; partial schema failures are explicit."""
    end = as_of or date.today()
    data: dict[str, pd.Series] = {}
    errors: dict[str, str] = {}
    live = csv_text is None
    if live:
        try:
            response = requests.get(
                AI_GPR_CSV,
                timeout=(5, 12),
                headers={"User-Agent": "MacroAnalyzerResearch/2.0"},
            )
            response.raise_for_status()
            if len(response.content) > 10_000_000:
                raise ValueError("AI-GPR source exceeds download size limit")
            csv_text = response.content.decode("utf-8-sig")
        except Exception as exc:
            # Remote exception text can reveal server details. Show type only.
            errors = {
                key: f"Researcher CSV download unavailable ({type(exc).__name__})"
                for key, _, _, _ in GPR_SERIES
            }
    if csv_text is not None:
        try:
            data, parse_errors = parse_ai_gpr_csv(csv_text)
            errors.update(parse_errors)
        except Exception as exc:
            errors = {
                key: f"Researcher CSV schema could not be read ({type(exc).__name__})"
                for key, _, _, _ in GPR_SERIES
            }

    output: list[dict] = []
    for key, label, _aliases, notes in GPR_SERIES:
        item = make_snapshot(
            _spec(key, label, notes),
            data.get(key, pd.Series(dtype=float)),
            end,
        )
        if live and item.get("timing"):
            item["timing"]["retrieved_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if item["status"] == "unavailable":
            item["error"] = errors.get(key, item.get("error"))
        # The direct researcher CSV is not an ALFRED/FRED vintage.
        item["provenance_note"] = "Researcher CSV; later updates can revise history."
        output.append(item)
    return output
