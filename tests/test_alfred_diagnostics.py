"""ALFRED diagnostics and permanent-error regression tests (no live API key)."""
from datetime import date

import pytest

from data.loaders.alfred_loader import (
    AlfredAPIError,
    fetch_asof_series,
    probe_alfred_connection,
)
from forecasting.recession_research import build_research_rows
from scripts.run_recession_research import main


class FakeResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def get(self, endpoint, *, params, timeout):
        self.calls.append((endpoint, dict(params), timeout))
        return self.responses.pop(0)


def test_alfred_http_error_contains_status_reason_but_not_api_key():
    secret = "topsecret-test-key"
    session = FakeSession([
        FakeResponse(400, {
            "error_code": 400,
            "error_message": (
                f"Request invalid at https://example.org/?api_key={secret} "
                f"with api_key={secret}"
            ),
        })
    ])
    with pytest.raises(AlfredAPIError) as exc:
        fetch_asof_series(
            "UNRATE", date(1980, 1, 31), date(1950, 1, 1),
            api_key=secret, session=session,
        )
    assert exc.value.status_code == 400
    assert "HTTP 400" in str(exc.value)
    assert secret not in str(exc.value)
    assert "https://" not in str(exc.value)
    assert len(session.calls) == 1


def test_alfred_transient_http_retries_once(monkeypatch):
    monkeypatch.setattr("data.loaders.alfred_loader.time.sleep", lambda _: None)
    session = FakeSession([
        FakeResponse(429, {"error_message": "Rate limited"}),
        FakeResponse(200, {"observations": [{
            "date": "2000-05-01", "value": "4.0",
            "realtime_start": "2000-06-30", "realtime_end": "2000-06-30",
        }]}),
    ])
    values = fetch_asof_series(
        "UNRATE", date(2000, 6, 30), date(1990, 1, 1),
        api_key="test-key", session=session,
    )
    assert len(session.calls) == 2
    assert values[0].value == 4.0


def test_preflight_checks_all_three_series():
    vintage = date(2000, 6, 30)
    session = FakeSession([
        FakeResponse(200, {"observations": [{
            "date": "2000-05-01", "value": "4.0",
            "realtime_start": "2000-06-30", "realtime_end": "2000-06-30",
        }]}),
        FakeResponse(400, {"error_message": "Invalid vintage"}),
    ])
    with pytest.raises(AlfredAPIError) as exc:
        probe_alfred_connection(as_of_date=vintage, api_key="test-key", session=session)
    assert "DGS10" in str(exc.value)
    assert len(session.calls) == 2


def test_research_stops_after_first_permanent_api_error():
    import pandas as pd

    session = FakeSession([FakeResponse(403, {"error_message": "Access denied"})])
    s = pd.Series([0] * 6, index=pd.date_range("1980-02-01", periods=6, freq="MS"))

    def fetcher(series, origin, start):
        return fetch_asof_series(series, origin, start, api_key="test-key", session=session)

    with pytest.raises(RuntimeError, match="ALFRED preflight failed.*HTTP 403"):
        build_research_rows(
            [date(1980, 1, 31), date(1980, 4, 30)],
            horizon=6, fetcher=fetcher, outcome_series=s,
        )
    assert len(session.calls) == 1


def test_preflight_only_exits_before_research(monkeypatch, capsys):
    from scripts import run_recession_research as script

    monkeypatch.setattr(script, "probe_alfred_connection", lambda **kwargs: {
        "series": {"UNRATE": {"count": 5}},
        "vintage": kwargs["as_of_date"].isoformat(),
    })
    assert main(["--start", "2000-01", "--end", "2000-01",
                 "--horizon", "6", "--preflight-only"]) == 0
    output = capsys.readouterr().out
    assert "2000-01-31" in output
