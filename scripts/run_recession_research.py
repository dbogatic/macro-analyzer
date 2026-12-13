"""Run a retrospective recession-research experiment; never register issued forecasts.

Example (requires FRED_API_KEY in local .env):
    python -m scripts.run_recession_research --start 1980-01 --end 2023-12 --horizon 6

Use --step-months 3 for a lower-API-volume quarterly-origin smoke test.
The historical ALFRED request count is three per origin plus one USREC fetch.
"""
from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path

import pandas as pd

from forecasting.recession_research import run_recession_research
from data.loaders.alfred_loader import probe_alfred_connection


def monthly_origins(start: str, end: str, *, step_months: int = 1) -> list[date]:
    if step_months < 1:
        raise ValueError("step_months must be positive")
    first, last = pd.Period(start, freq="M"), pd.Period(end, freq="M")
    if first > last:
        raise ValueError("start must not exceed end")
    return [period.end_time.date() for period in
            pd.period_range(first, last, freq="M")[::step_months]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", default="1980-01", help="First origin, YYYY-MM")
    parser.add_argument("--end", default="2023-12", help="Last origin, YYYY-MM")
    parser.add_argument("--horizon", type=int, choices=(6, 12), required=True)
    parser.add_argument("--step-months", type=int, default=1)
    parser.add_argument("--min-train", type=int, default=60)
    parser.add_argument("--outcome-lag-months", type=int, default=12)
    parser.add_argument("--output-dir", default="research_outputs")
    parser.add_argument("--preflight-only", action="store_true",
                        help="Test one ALFRED historical vintage and exit without running research")
    args = parser.parse_args(argv)
    origins = monthly_origins(args.start, args.end, step_months=args.step_months)
    if len(origins) > 600:
        parser.error("At most 600 forecast origins per invocation")
    if not origins:
        parser.error("No forecast origins selected")
    print(
        "Checking all three historical ALFRED feature series at the first "
        "requested forecast origin; credentials are not printed...",
        flush=True,
    )
    try:
        diagnostic = probe_alfred_connection(as_of_date=origins[0])
    except Exception as exc:
        # ALFRED API failures are sanitized by the loader. No API key or URL.
        print(f"ALFRED preflight FAILED: {exc}", flush=True)
        return 1
    print(json.dumps(diagnostic, indent=2), flush=True)
    if args.preflight_only:
        return 0
    if len(origins) > 600:
        parser.error("At most 600 forecast origins per invocation")
    if not origins:
        parser.error("No forecast origins selected")
    print(
        f"Retrospective research only: {len(origins)} origins, {3*len(origins)} "
        "ALFRED feature requests plus USREC; no historical issued forecasts."
    )
    result = run_recession_research(
        origins, horizon=args.horizon, min_train=args.min_train,
        outcome_lag_months=args.outcome_lag_months,
    )
    dest = Path(args.output_dir)
    dest.mkdir(parents=True, exist_ok=True)
    stem = f"usrec_h{args.horizon}_{args.start}_{args.end}_step{args.step_months}"
    (dest / f"{stem}.json").write_text(
        json.dumps(result, indent=2, allow_nan=False), encoding="utf-8"
    )
    pd.DataFrame(result["forecasts"]).to_csv(dest / f"{stem}.csv", index=False)
    print(json.dumps(result["evaluation"], indent=2))
    print(f"Wrote research artifacts to: {dest.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
