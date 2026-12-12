"""Leakage-aware retrospective US recession research (not issued forecasts).

Features must have been observed as of each origin. Labels are later-known
USREC classifications, not contemporaneously announced recession determinations.
Only fully matured labels can be used in a walk-forward training window.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import math

import numpy as np
import pandas as pd


FEATURE_NAMES = ("unemployment", "term_spread", "unemployment_3m_change")


@dataclass(frozen=True)
class OriginRow:
    origin: date
    features: tuple[float, float, float] | None
    target_end: date
    outcome: int | None
    reason: str = ""


def recession_outcomes(origins: list[date], usrec: pd.Series, horizon: int) -> dict[date, tuple[date, int | None]]:
    """Next H FULL calendar months: any USREC=1. Incomplete windows are unknown."""
    if horizon not in (6, 12):
        raise ValueError("Supported recession horizons are 6 and 12 months")
    if usrec.empty:
        raise ValueError("USREC history is empty")
    months = {}
    for dt, raw in usrec.items():
        month = pd.Period(dt, freq="M")
        val = float(raw)
        if not math.isfinite(val) or val not in (0.0, 1.0):
            raise ValueError("USREC requires valid binary observations")
        if month in months:
            raise ValueError("Multiple USREC observations in one month")
        months[month] = int(val)
    output = {}
    for origin in origins:
        base = pd.Period(origin, freq="M")
        future = [base + offset for offset in range(1, horizon + 1)]
        end = future[-1].end_time.date()
        outcome = int(any(months[m] == 1 for m in future)) if all(m in months for m in future) else None
        output[origin] = (end, outcome)
    return output


def _fit_logit(x: np.ndarray, y: np.ndarray, regularization: float = 1.0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Penalized binomial GLM fit with IRLS; scaler fitted on TRAINING rows only."""
    if len(set(y.tolist())) < 2:
        raise ValueError("Both classes required to estimate a logistic model")
    mean = x.mean(axis=0)
    scale = x.std(axis=0)
    scale = np.where(scale < 1e-12, 1.0, scale)
    z = np.column_stack([np.ones(len(x)), (x - mean) / scale])
    beta = np.zeros(z.shape[1])
    penalty = np.diag([0.0] + [regularization] * x.shape[1])
    for _ in range(120):
        logits = np.clip(z @ beta, -35, 35)
        probs = 1.0 / (1.0 + np.exp(-logits))
        weights = np.maximum(probs * (1.0 - probs), 1e-8)
        gradient = z.T @ (y - probs) - penalty @ beta
        hessian = (z.T * weights) @ z + penalty + np.eye(z.shape[1]) * 1e-9
        step = np.linalg.solve(hessian, gradient)
        beta += step
        if np.max(np.abs(step)) < 1e-8:
            break
    return beta, mean, scale


def walk_forward(
    rows: list[OriginRow], *, horizon: int, min_train: int = 60, outcome_lag_months: int = 12,
) -> tuple[list[dict], dict]:
    """Expanding-window retrospective backtest with an explicit label-knowledge lag.

    Training rows must have a target window ending at least outcome_lag_months
    before the prediction origin. The lag is an ASSUMPTION, not a verified NBER
    announcement date; final NBER labels remain hindsight research outcomes.
    """
    if horizon not in (6, 12):
        raise ValueError("Supported recession horizons are 6 and 12 months")
    if min_train < 12 or outcome_lag_months < 0:
        raise ValueError("Invalid training size or outcome lag")
    sorted_rows = sorted(rows, key=lambda r: r.origin)
    if len({r.origin for r in sorted_rows}) != len(sorted_rows):
        raise ValueError("Duplicate forecast origins")
    history: list[dict] = []
    statuses: dict[str, int] = {}
    for current in sorted_rows:
        reason = ""
        if current.features is None or len(current.features) != len(FEATURE_NAMES):
            reason = current.reason or "missing_features"
        elif not all(math.isfinite(v) for v in current.features):
            reason = "nonfinite_features"
        elif current.outcome is None:
            reason = "unmatured_outcome"
        else:
            cutoff = pd.Period(current.origin, freq="M") - outcome_lag_months
            train = [
                past for past in sorted_rows
                if past.origin < current.origin and past.outcome in (0, 1)
                and past.features is not None
                and len(past.features) == len(FEATURE_NAMES)
                and all(math.isfinite(v) for v in past.features)
                and pd.Period(past.target_end, freq="M") < cutoff
            ]
            if len(train) < min_train:
                reason = "insufficient_matured_training"
            elif len({past.outcome for past in train}) < 2:
                reason = "training_has_one_class"
            else:
                x = np.asarray([past.features for past in train], dtype=float)
                y = np.asarray([past.outcome for past in train], dtype=float)
                beta, mean, scale = _fit_logit(x, y)
                input_vector = np.r_[1.0, (np.asarray(current.features) - mean) / scale]
                raw = np.clip(float(input_vector @ beta), -35.0, 35.0)
                probability = float(1.0 / (1.0 + np.exp(-raw)))
                # Empirical frequency from exactly the training cases, not all history.
                baseline = float(y.mean())
                history.append({
                    "origin": current.origin.isoformat(),
                    "target_end": current.target_end.isoformat(),
                    "horizon_months": horizon,
                    "outcome": current.outcome,
                    "probability": probability,
                    "baseline": baseline,
                    "training_n": len(train),
                    "training_events": int(y.sum()),
                })
        if reason:
            statuses[reason] = statuses.get(reason, 0) + 1

    def scores(field: str) -> dict:
        if not history:
            return {"brier": None, "log_loss": None}
        probabilities = np.array([h[field] for h in history])
        labels = np.array([h["outcome"] for h in history])
        clipped = np.clip(probabilities, 1e-15, 1 - 1e-15)
        return {
            "brier": float(np.mean((probabilities - labels) ** 2)),
            "log_loss": float(-np.mean(labels * np.log(clipped) + (1 - labels) * np.log(1 - clipped))),
        }

    results = {
        "horizon_months": horizon,
        "origins": len(sorted_rows),
        "evaluated": len(history),
        "excluded": len(sorted_rows) - len(history),
        "exclusion_reasons": dict(sorted(statuses.items())),
        "model": scores("probability"),
        "expanding_base_rate": scores("baseline"),
        "method": "retrospective_alFRED_features_final_USREC_labels",
        "outcome_lag_months_assumed": outcome_lag_months,
        "warning": (
            "Retrospective evaluation only. Final USREC labels are not dated to NBER "
            "announcement availability. Outcomes have overlapping windows. Scores "
            "are descriptive, not evidence of calibrated predictive skill."
        ),
    }
    return history, results
