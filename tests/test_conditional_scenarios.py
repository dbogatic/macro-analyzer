"""Economic pattern tests use synthetic readings and no provider credentials."""
import pytest

from data.conditional_scenarios import evaluate_scenarios, SCENARIOS
from llm.monitor_report import deterministic_report, build_monitor_evidence
from llm.evidence_shock import unassessed


@pytest.mark.parametrize("index", range(4))
def test_scenario_support_mixed_reverse_flat_and_missing(index):
    scenario = SCENARIOS[index]
    rows = [dict(series_id=code, status="available", change_3m=sign)
            for code, _, sign in scenario.tests]

    def state():
        return evaluate_scenarios(rows)[index]["state"]

    assert state() == "All conditions met"
    rows[0]["change_3m"] *= -1
    assert state() == "Mixed evidence"
    for row in rows[1:]:
        row["change_3m"] *= -1
    assert state() == "Opposite pattern"
    rows[-1]["change_3m"] = 0
    assert state() == "Inconclusive"
    rows[-1]["change_3m"] = None
    assert state() == "Insufficient data"
    rows.pop()
    assert state() == "Insufficient data"


def test_stale_inflation_cannot_confirm_energy_pressure():
    rows = [dict(series_id=code, status="stale" if code == "PCEPILFE" else "available",
                 change_3m=sign, value=1., unit="%", label=label)
            for code, label, sign in SCENARIOS[2].tests]
    evidence = build_monitor_evidence(rows, [], unassessed("No news"))
    for mode in ("short", "long"):
        report = deterministic_report(evidence, mode)
        separator = " | " if mode == "short" else " · "
        assert f"Energy and inflation pressure{separator}Insufficient data" in report
        assert "Core inflation stale [D2]" in report
        assert "Confirm" in report and "opposite" in report
    assert "**Invalidate**" in report
