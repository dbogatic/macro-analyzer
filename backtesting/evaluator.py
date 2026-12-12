from __future__ import annotations

import pandas as pd


def extract_downside_prob(results: list[dict]) -> pd.DataFrame:
    rows = []
    for result in results:
        for scenario in result["scenarios"]:
            if "Downside" in scenario["name"]:
                rows.append({
                    "date": result["date"],
                    "downside_prob": sum(scenario["probability"]) / 2,
                })
    return pd.DataFrame(rows)


def evaluate_trend(df: pd.DataFrame) -> dict:
    if df.empty:
        return {"error": "No downside scenario data."}
    return {
        "start": float(df["downside_prob"].iloc[0]),
        "end": float(df["downside_prob"].iloc[-1]),
        "change": float(df["downside_prob"].iloc[-1] - df["downside_prob"].iloc[0]),
    }


def summarize_backtest_coverage(results: list[dict]) -> dict:
    """Audit every historical month, including skipped/incomplete observations.

    Missing input counts refer to monthly observations, not independent API
    failures. This deliberately does not fill missing data or infer predictions.
    """
    missing_counts: dict[str, int] = {}
    error_counts: dict[str, int] = {}
    valid = 0
    for result in results:
        if result.get("scenarios"):
            valid += 1
            continue
        for component in result.get("missing_components", []):
            missing_counts[component] = missing_counts.get(component, 0) + 1
        reason = str(result.get("error") or "No scenarios generated")
        error_counts[reason] = error_counts.get(reason, 0) + 1
    return {
        "total_months": len(results),
        "valid_months": valid,
        "excluded_months": len(results) - valid,
        "missing_components": dict(sorted(missing_counts.items())),
        "exclusion_reasons": dict(sorted(error_counts.items())),
    }
