import pytest

from data.economic_synthesis import closing_markdown, economic_synthesis
from data.reader_briefing import reader_briefing
from llm.evidence_shock import unassessed
from llm.monitor_report import build_monitor_evidence, create_monitor_report


def row(code, value, change, **extra):
    return dict(series_id=code, label=code, unit="%", value=value, change_3m=change,
                observation_date="2026-10-01", status="available") | extra


def readings():
    return [
        row("PCEC96", 2.5, .12, timing={"period": "2026-10", "due": "2026-12-23",
                                        "next_period": "2026-11-01", "basis": "Latest scheduled period"}),
        row("DSPIC96", 1.61, .23), row("INDPRO", 1.84, .53),
        row("UNRATE", 4., -.1), row("ICSA", 181000, -17000, unit="claims"),
        row("PAYEMS", .48, .1), row("AWHAETP", 34.4, 0., unit="hours"),
        row("PCEPILFE", 3.26, .27, annualized_3m=3.63), row("T10YIE", 2.15, -.19),
        row("BAMLH0A0HYM2", 3.57, .91, unit="pp"), row("BAMLC0A0CM", .96, .19, unit="pp"),
        row("DRTSCILM", 1.7, 1.7, timing={"period": "2026Q3", "basis": "Age limit 180 days"}),
    ]


@pytest.mark.parametrize("mode", ["short", "long"])
def test_reports_end_with_the_same_reproducible_assessment(mode):
    data = readings()
    evidence = build_monitor_evidence(data, [], unassessed("No news"))
    result = economic_synthesis(data)
    assert result == evidence["synthesis"]
    report, _ = create_monitor_report(evidence, mode=mode, use_ai=False)
    assert report.endswith(closing_markdown(result))
    assert "credit" in result["assessment"].lower() and "claims fell" in result["assessment"]
    assert "scheduled BEA release for November 2026" in result["watch"]
    assert "3.63%" in result["dimensions"]["Inflation"]["detail"]
    assert result["dimensions"]["Monetary policy"]["usable"] is False
    assert ("## Economic assessment" in report) == (mode == "long")
    assert ("## Release timing" in report) == (mode == "long")


@pytest.mark.parametrize("share,expected", [(5., "Flat"), (-5., "Flat"), (5.1, "Consistent"), (-5.1, "Contrary")])
def test_bank_standard_uses_net_share_even_when_share_change_has_other_sign(share, expected):
    rows = readings()
    rows[-1].update(value=share, change_3m=-8.1)
    credit = next(f for f in reader_briefing(rows)["findings"] if f["series_id"] == "BAMLH0A0HYM2")
    assert any("bank tightening" in text for text in credit["checks"][expected])
    view = economic_synthesis(rows)["dimensions"]["Credit"]["view"]
    assert ("unchanged" in view) == (abs(share) <= 5)


def test_stale_or_misaligned_data_cannot_drive_household_conclusion():
    data = readings()
    data[1]["observation_date"] = "2026-09-01"
    result = economic_synthesis(data)
    assert not result["dimensions"]["Household demand"]["usable"]
    assert "Limited" in result["confidence"]
    data[0]["status"] = "stale"
    result = economic_synthesis(data)
    assert not result["dimensions"]["Activity"]["usable"]
    assert "scheduled BEA" not in result["watch"]
    assert not any("take-home pay" in action for action in result["actions"])


def test_missing_inputs_and_adverse_labor_case():
    result = economic_synthesis([])
    assert all(not item["usable"] for item in result["dimensions"].values())
    assert "Limited" in result["confidence"]
    data = readings()
    data[3]["change_3m"] = .3
    data[4]["change_3m"] = 25000
    result = economic_synthesis(data)
    assert "rising claims" in result["assessment"]
    assert "liquid savings" in result["actions"][0]
