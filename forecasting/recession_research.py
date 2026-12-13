"""Build retrospective monthly recession research rows with ALFRED feature vintages.

This module never registers retrospective simulations as actual issued forecasts.
Final USREC labels are used only to score completed future windows.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import pandas as pd

from data.loaders.alfred_loader import AlfredAPIError, fetch_asof_series
from data.loaders.fred_loader import load_series_range
from forecasting.recession_model import OriginRow, recession_outcomes, walk_forward


SERIES_MAP = {
    "unemployment": "UNRATE",
    "treasury_10y": "DGS10",
    "treasury_2y": "DGS2",
}
MODEL_VERSION = "research-v1"


@dataclass(frozen=True)
class ResearchBuild:
    rows: list[OriginRow]
    retrieval_errors: dict[str, str]
    feature_sources: dict[str, str]


def _feature_vector(origin: date, history_start: date, *, fetcher) -> tuple[float, float, float]:
    """Monthly UNRATE and as-of Treasury yields; explicit staleness cutoffs."""
    unemp = fetcher("UNRATE", origin, history_start)
    ten = fetcher("DGS10", origin, history_start)
    two = fetcher("DGS2", origin, history_start)
    if not unemp or not ten or not two:
        raise ValueError("No vintage observations for one or more required features")
    u_latest, ten_latest, two_latest = unemp[-1], ten[-1], two[-1]
    if (origin - u_latest.observation_date).days > 93:
        raise ValueError("Stale unemployment observation (>93 days)")
    if (origin - ten_latest.observation_date).days > 21 or (origin - two_latest.observation_date).days > 21:
        raise ValueError("Stale Treasury yield observation (>21 days)")
    month = pd.Period(u_latest.observation_date, freq="M")
    prior_month = month - 3
    by_month = {pd.Period(obs.observation_date, freq="M"): obs for obs in unemp}
    if len(by_month) != len(unemp):
        raise ValueError("Duplicate unemployment observations within a calendar month")
    prior = by_month.get(prior_month)
    if prior is None:
        raise ValueError("Three-month unemployment trend unavailable in vintage")
    return (
        float(u_latest.value),
        float(ten_latest.value - two_latest.value),
        float(u_latest.value - prior.value),
    )


def build_research_rows(
    origins: list[date], *, horizon: int, history_start: date = date(1950, 1, 1),
    fetcher=fetch_asof_series, outcome_series: pd.Series | None = None,
) -> ResearchBuild:
    """Fetch three ALFRED vintages per origin, with no revised-feature fallback.

    Current revised USREC is explicitly outcome-only. FRED/ALFRED requests
    need an API key; a network error is recorded and never converted to a zero.
    """
    if len(set(origins)) != len(origins):
        raise ValueError("Duplicate origins")
    if outcome_series is None:
        raise ValueError("Pass a verified final USREC series for retrospective scoring")
    outcome_map = recession_outcomes(origins, outcome_series, horizon)
    rows = []
    errors = {}
    for origin in sorted(origins):
        end, outcome = outcome_map[origin]
        try:
            features = _feature_vector(origin, history_start, fetcher=fetcher)
            reason = ""
        except (KeyboardInterrupt, SystemExit):
            raise
        except AlfredAPIError as exc:
            if exc.status_code in (400, 401, 403, 404, 422):
                raise RuntimeError(
                    f"ALFRED preflight failed at {origin.isoformat()}: {exc}"
                ) from None
            features = None
            reason = f"ALFRED_HTTP_{exc.status_code}"
            errors[origin.isoformat()] = reason
        except Exception as exc:
            features = None
            # Avoid saving original exceptions that might expose credentials.
            reason = type(exc).__name__
            errors[origin.isoformat()] = reason
        rows.append(OriginRow(
            origin=origin, features=features, target_end=end,
            outcome=outcome, reason=reason,
        ))
    return ResearchBuild(rows, errors, dict(SERIES_MAP))


def run_recession_research(
    origins: list[date], *, horizon: int, history_start: date = date(1950, 1, 1),
    min_train: int = 60, outcome_lag_months: int = 12,
    fetcher=fetch_asof_series, outcome_series: pd.Series | None = None,
) -> dict:
    """Return inspectable, explicitly retrospective forecasts and diagnostics."""
    if outcome_series is None:
        if not origins:
            raise ValueError("At least one origin is required")
        # Retrieve final labels only: never use this to populate feature vectors.
        outcome_series = load_series_range(
            "USREC", min(origins).isoformat(),
            (pd.Period(max(origins), freq="M") + horizon).end_time.date().isoformat(),
        )
    build = build_research_rows(
        origins, horizon=horizon, history_start=history_start,
        fetcher=fetcher, outcome_series=outcome_series,
    )
    forecasts, evaluation = walk_forward(
        build.rows, horizon=horizon, min_train=min_train,
        outcome_lag_months=outcome_lag_months,
    )
    return {
        "model_version": MODEL_VERSION,
        "forecasts": forecasts,
        "evaluation": evaluation,
        "fetch_errors": build.retrieval_errors,
        "series_map": build.feature_sources,
        "label_series": "USREC (final retrospective outcome labels)",
        "feature_source": "ALFRED point-in-time vintages (calendar-day cutoff)",
        "provenance_warning": (
            "Dates of NBER recession determinations are not reconstructed. "
            "Forecast origins are retrospective, NOT historical issuance records."
        ),
    }
