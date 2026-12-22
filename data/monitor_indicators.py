"""Source-attributed FRED macro indicators, with no proprietary probabilities.

Only deterministic transforms of source observations are returned. Every value
retains an observation date; no heuristic recession or scenario likelihood is
computed. Historical FRED observations can be revised and are not automatically
equivalent to point-in-time ALFRED vintages.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Callable

import pandas as pd

from data.indicator_context import historical_context
from data.trend_analysis import quarter_history
from data.release_context import enrich_releases, period_label
from data.loaders.fred_loader import load_series_range


@dataclass(frozen=True)
class IndicatorSpec:
    key: str
    label: str
    series_id: str
    group: str
    unit: str
    frequency: str  # daily, weekly, monthly or quarterly
    max_age_days: int
    transformation: str = "level"
    notes: str = ""
    publisher: str = "FRED"
    source_url_override: str | None = None

    @property
    def source_url(self) -> str:
        return self.source_url_override or f"https://fred.stlouisfed.org/series/{self.series_id}"


# Values are published series, with calendar-matched growth for yoy12 entries.
# USREC and smoothed probabilities are deliberately NOT included: retrospective
# recession-state labels are not a forward-looking recession forecast.
# RECRISKUSP50 is an independently published NOWCAST distributed by FRED;
# it is displayed as published, never treated as our proprietary prediction.
INDICATORS: tuple[IndicatorSpec, ...] = (
    IndicatorSpec(
        "recession_nowcast", "Published recession probability (nowcast)",
        "RECRISKUSP50", "Recession nowcast", "%", "monthly", 65,
        notes="Furno and Giannone / RecessionRisk.com median estimate, distributed "
              "by FRED. Probability the US is currently in recession, NOT "
              "a forecast of a new recession within the next 6–12 months. "
              "Source is external researchers, not a Federal Reserve model.",
    ),
    IndicatorSpec(
        "industrial_production", "Industrial production growth (YoY)",
        "INDPRO", "Growth / activity", "%", "monthly", 65,
        transformation="yoy12",
        notes="Federal Reserve industrial production index, transformed to "
              "year-over-year percentage change; revisions may affect history.",
    ),
    IndicatorSpec(
        "unemployment", "Unemployment rate", "UNRATE", "Labor market",
        "%", "monthly", 65,
        notes="Monthly unemployment rate; an observation, not a recession forecast.",
    ),
    IndicatorSpec(
        "sahm", "Real-time Sahm Rule indicator", "SAHMREALTIME", "Labor market",
        "pp", "monthly", 65,
        notes="A rise of at least 0.50 percentage points is the customary Sahm trigger. "
              "This is primarily a recession-onset detection indicator, not a "
              "six-month-ahead probability forecast.",
    ),
    IndicatorSpec(
        "claims", "Initial unemployment claims", "ICSA", "Labor market",
        "claims", "weekly", 21,
        notes="Seasonally adjusted weekly initial claims. Comparison windows "
              "are 13 and 52 weeks; release revisions remain possible.",
    ),
    IndicatorSpec(
        "core_pce", "Core PCE inflation (YoY)", "PCEPILFE", "Inflation",
        "%", "monthly", 75, transformation="yoy12",
        notes="Derived from the published core PCE price index: "
              "(index / same month one year earlier - 1) × 100.",
    ),
    IndicatorSpec(
        "curve", "10Y minus 3M Treasury spread", "T10Y3M", "Interest rates",
        "pp", "daily", 15,
        notes="Published Treasury yield spread in percentage points. "
              "Negative values indicate inversion; not a recession probability.",
    ),
    IndicatorSpec(
        "nfci", "Chicago Fed financial conditions index", "NFCI",
        "Financial conditions", "index", "weekly", 21,
        notes="Standardized weekly financial conditions: positive is tighter "
              "than the historical average; negative is looser.",
    ),
    IndicatorSpec(
        "wti_oil", "WTI crude oil spot price", "DCOILWTICO",
        "Energy", "USD/bbl", "daily", 15,
        publisher="U.S. Energy Information Administration (via FRED)",
        notes="EIA Cushing WTI crude spot benchmark in USD per barrel; "
              "reported movements do not by themselves establish a geopolitical shock.",
    ),
    IndicatorSpec(
        "brent_oil", "Brent crude oil spot price", "DCOILBRENTEU",
        "Energy", "USD/bbl", "daily", 15,
        publisher="U.S. Energy Information Administration (via FRED)",
        notes="EIA Brent Europe crude spot benchmark, USD per barrel. "
              "Brent and WTI can respond differently to regional and global supply factors.",
    ),
    IndicatorSpec(
        "natural_gas", "Henry Hub natural gas spot price", "DHHNGSP",
        "Energy", "USD/MMBtu", "daily", 15,
        publisher="U.S. Energy Information Administration (via FRED)",
        notes="EIA Henry Hub spot price in dollars per million British thermal units. "
              "Seasonality, storage and weather can drive prices independently of geopolitical events.",
    ),
    IndicatorSpec(
        "gasoline", "U.S. regular gasoline retail price", "GASREGW",
        "Energy", "USD/gal", "weekly", 21,
        publisher="U.S. Energy Information Administration (via FRED)",
        notes="EIA national retail regular gasoline, dollars per gallon, including taxes. "
              "Weekly data are not seasonally adjusted and are observed on Mondays.",
    ),
    IndicatorSpec(
        "hy_oas", "High-yield option-adjusted spread", "BAMLH0A0HYM2",
        "Financial conditions", "pp", "daily", 21,
        notes="Actual published high-yield option-adjusted spread. "
              "No Baa-to-Treasury proxy or multiplier is used.",
    ),
    IndicatorSpec(
        "real_spending", "Real consumer spending growth (YoY)", "PCEC96",
        "Growth / activity", "%", "monthly", 75, "yoy12",
        notes="BEA inflation-adjusted spending, seasonally adjusted annual rate. "
              "Growth compares with the same month last year.",
    ),
    IndicatorSpec(
        "real_income", "Real disposable income growth (YoY)", "DSPIC96",
        "Growth / activity", "%", "monthly", 75, "yoy12",
        notes="BEA inflation-adjusted disposable income, seasonally adjusted annual rate. "
              "National totals can differ from an individual household's experience.",
    ),
    IndicatorSpec(
        "payrolls", "Nonfarm payroll growth (YoY)", "PAYEMS",
        "Labor market", "%", "monthly", 65, "yoy12",
        notes="BLS seasonally adjusted payroll jobs. Growth measures net employment change over a year.",
    ),
    IndicatorSpec(
        "continued_claims", "Continuing unemployment claims", "CCSA",
        "Labor market", "claims", "weekly", 28,
        notes="Department of Labor seasonally adjusted insured unemployment. Excludes many unemployed workers.",
    ),
    IndicatorSpec(
        "hours", "Average weekly hours in the private sector", "AWHAETP",
        "Labor market", "hours", "monthly", 65,
        notes="BLS seasonally adjusted weekly hours for all private nonfarm employees.",
    ),
    IndicatorSpec(
        "bank_standards", "Net share of banks tightening business loan standards", "DRTSCILM",
        "Financial conditions", "%", "quarterly", 180,
        notes="Federal Reserve survey of domestic banks on loans to large and middle-market firms. "
              "Absolute net shares up to 5% are broadly unchanged. The reported changes generally cover the quarter before the survey label.",
    ),
    IndicatorSpec(
        "ig_oas", "Investment-grade corporate option-adjusted spread", "BAMLC0A0CM",
        "Financial conditions", "pp", "daily", 21,
        notes="ICE BofA US Corporate Index spread over the benchmark curve.",
    ),
    IndicatorSpec(
        "treasury_10y", "10-year Treasury yield", "DGS10",
        "Interest rates", "%", "daily", 15,
        notes="Federal Reserve constant maturity yield. Changes affect the valuation of fixed cash flows.",
    ),
    IndicatorSpec(
        "mortgage", "30-year fixed mortgage rate", "MORTGAGE30US",
        "Interest rates", "%", "weekly", 21,
        notes="Freddie Mac national average for new borrowing. Individual offers vary.",
    ),
    IndicatorSpec(
        "breakeven", "10-year breakeven inflation rate", "T10YIE",
        "Inflation", "%", "daily", 15,
        notes="St. Louis Fed market measure of inflation compensation. Risk and liquidity premiums can affect it.",
    ),
)


def _normalize_series(raw: pd.Series, as_of: date) -> pd.Series:
    """Sort, numeric-clean, dedupe and truncate to observations on/before as_of."""
    series = pd.Series(raw.copy())
    series.index = pd.to_datetime(series.index)
    if series.index.tz is not None:
        series.index = series.index.tz_localize(None)
    series = pd.to_numeric(series, errors="coerce").replace(
        [float("inf"), float("-inf")], float("nan")
    ).dropna()
    series = series[series.index.normalize() <= pd.Timestamp(as_of)]
    return series.sort_index().loc[lambda s: ~s.index.duplicated(keep="last")]


def _to_yoy_monthly(series: pd.Series) -> pd.Series:
    """Require the *same calendar month* a year earlier, not 12 positions ago."""
    if series.empty:
        return series
    monthly = series.groupby(series.index.to_period("M")).last()
    month_to_value = monthly.to_dict()
    last_dates = series.groupby(series.index.to_period("M")).apply(
        lambda values: values.index[-1]
    )
    transformed = {
        last_dates[period]: 100.0 * (float(value) / float(month_to_value[period - 12]) - 1)
        for period, value in monthly.items()
        if period - 12 in month_to_value and month_to_value[period - 12] != 0
    }
    return pd.Series(transformed, dtype=float).sort_index()


def _comparison_value(
    series: pd.Series, latest: pd.Timestamp, months: int, frequency: str
) -> float | None:
    if frequency in ("monthly", "quarterly"):
        target_period = latest.to_period("M") - months
        values = series[series.index.to_period("M") == target_period]
        return float(values.iloc[-1]) if not values.empty else None

    if frequency == "weekly":
        # 13 weeks is the canonical quarterly comparison; 52 weeks annual.
        target = latest - pd.Timedelta(weeks=months * 13 // 3)
        tolerance_days = 7
    else:
        target = latest - pd.DateOffset(months=months)
        tolerance_days = 10

    earlier = series[series.index <= target]
    if earlier.empty:
        return None
    prior_date = earlier.index[-1]
    if (target - prior_date).days > tolerance_days:
        return None
    return float(earlier.iloc[-1])


def make_snapshot(spec: IndicatorSpec, raw: pd.Series, as_of: date) -> dict:
    """Convert observations to a provenance-aware snapshot without model scores."""
    series = _normalize_series(raw, as_of)
    levels = series
    if spec.transformation == "yoy12":
        series = _to_yoy_monthly(series)
    if series.empty:
        return {
            "key": spec.key, "label": spec.label, "group": spec.group,
            "series_id": spec.series_id, "source_url": spec.source_url,
            "unit": spec.unit, "notes": spec.notes, "publisher": spec.publisher,
            "value": None, "observation_date": None, "age_days": None,
            "status": "unavailable", "change_3m": None,
            "change_12m": None, "chart": [], "error": "No usable observations",
        }
    latest_date = series.index[-1]
    value = float(series.iloc[-1])
    age = (as_of - latest_date.date()).days
    annualized = None
    if spec.series_id in {"PCEPILFE", "PCEC96", "DSPIC96"}:
        previous = _comparison_value(levels, latest_date, 3, "monthly")
        if previous and previous > 0 and levels.loc[latest_date] > 0:
            annualized = float(100 * ((levels.loc[latest_date] / previous) ** 4 - 1))
    aligned = series
    if spec.series_id == "DRTSCILM":
        # The survey reports changes over the preceding three months. Preserve its
        # original source label for snapshot comparisons and align only the history.
        aligned = series.copy()
        aligned.index = aligned.index - pd.DateOffset(months=3)
    prev3 = _comparison_value(series, latest_date, 3, spec.frequency)
    prev6 = _comparison_value(series, latest_date, 6, spec.frequency)
    prev12 = _comparison_value(series, latest_date, 12, spec.frequency)
    return {
        "key": spec.key, "label": spec.label, "group": spec.group,
        "series_id": spec.series_id, "source_url": spec.source_url,
        "unit": spec.unit, "notes": spec.notes, "publisher": spec.publisher,
        "value": value, "observation_date": latest_date.date().isoformat(),
        "age_days": age,
        "timing": {"period": period_label(spec.series_id, latest_date, spec.frequency),
                   "basis": f"Age limit {spec.max_age_days} days"},
        "annualized_3m": annualized,
        "quarter_closes": quarter_history(aligned, spec.frequency, as_of),
        "history": historical_context(aligned, quarterly=spec.frequency == "quarterly"),
        "status": "stale" if age > spec.max_age_days else "available",
        "change_3m": None if prev3 is None else value - prev3,
        "prior_change_3m": None if prev3 is None or prev6 is None else prev3 - prev6,
        "change_12m": None if prev12 is None else value - prev12,
        "chart": [
            {"date": dt.date().isoformat(), "value": float(v)}
            for dt, v in series.tail(160).items()
        ],
        "error": None,
    }


def fetch_monitor_snapshots(
    as_of: date | None = None,
    fetcher: Callable[[str, str, str], pd.Series] = load_series_range,
) -> list[dict]:
    """Fetch each FRED series independently; isolate outages per indicator."""
    end = as_of or date.today()
    start = (pd.Timestamp(end) - pd.DateOffset(years=22)).date()
    output: list[dict] = []
    for spec in INDICATORS:
        try:
            raw = fetcher(spec.series_id, start.isoformat(), end.isoformat())
            item = make_snapshot(spec, raw, end)
            if fetcher is load_series_range and item.get("timing"):
                item["timing"]["retrieved_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        except Exception as exc:
            # Provider errors can contain request URLs/keys. Never echo exception.
            item = make_snapshot(spec, pd.Series(dtype=float), end)
            item["error"] = f"FRED retrieval failed ({type(exc).__name__})"
        output.append(item)
    if fetcher is load_series_range and end == date.today():
        enrich_releases(output, datetime.now(timezone.utc))
    return output
