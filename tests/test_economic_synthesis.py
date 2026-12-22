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
    assert "credit" in result["assessment"].lower() and "Neither initial claims nor unemployment rose materially" in result["assessment"]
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
    assert "Limited" in result["coverage"]
    data[0]["status"] = "stale"
    result = economic_synthesis(data)
    assert not result["dimensions"]["Activity"]["usable"]
    assert "scheduled BEA" not in result["watch"]
    assert not any("take-home pay" in action for action in result["actions"])


def test_missing_inputs_and_adverse_labor_case():
    result = economic_synthesis([])
    assert all(not item["usable"] for item in result["dimensions"].values())
    assert "Limited" in result["coverage"]
    data = readings()
    data[3]["change_3m"] = .3
    data[4]["change_3m"] = 25000
    result = economic_synthesis(data)
    assert "rising claims" in result["assessment"]
    assert "liquid savings" in result["actions"][0]


def test_divergent_labor_signals_and_reversal():
    stable = readings() + [row("CCSA", 1750000, -30000, unit="claims")]
    base = economic_synthesis(stable)
    changes = {"PAYEMS": (-1.5, -2), "AWHAETP": (33.5, -.9), "CCSA": (2150000, 400000)}
    stressed = [dict(r, value=changes[r["series_id"]][0], change_3m=changes[r["series_id"]][1])
                if r["series_id"] in changes else r for r in stable]
    result = economic_synthesis(stressed)
    assert "Payrolls fell year over year" in result["assessment"]
    assert "weekly hours fell" in result["assessment"] and "continuing claims rose" in result["assessment"]
    assert "Longer job searches" in result["assessment"] and "JOLTS" in result["watch"]
    assert "liquid savings" in result["actions"][0]
    assert base["coverage"] == result["coverage"]
    assert base["labor_interpretation"] != result["labor_interpretation"]
    stressed[-1]["status"] = "stale"
    partial = economic_synthesis(stressed)
    assert "continuing claims" in partial["coverage"]
    assert "Longer job searches" not in partial["assessment"]
    assert "hours fell" in partial["assessment"]
    for r in stressed:
        if r["series_id"] in changes:
            r["change_3m"] *= -1
            r["value"] = abs(r["value"])
            r["status"] = "available"
    recovered = economic_synthesis(stressed)
    assert "liquid savings" not in recovered["actions"][0]
    assert "Longer job searches" not in recovered["assessment"]


def test_small_claims_movements_cannot_flip_headline_or_credit_takeaway():
    def outputs(delta):
        rows = readings()
        rows[4]["change_3m"] = delta
        s = economic_synthesis(rows)
        return s["assessment"], s["actions"], s["watch"], reader_briefing(rows)["findings"][0]["takeaway"]
    assert outputs(-19999) == outputs(-1) == outputs(0) == outputs(1) == outputs(19999)
    assert outputs(-20000) != outputs(0) != outputs(20000)


def test_weaker_growth_is_not_a_payroll_decline_and_missing_release_limits_conclusion():
    rows = readings()
    rows[5].update(value=.4, change_3m=-.3)
    result = economic_synthesis(rows)
    assert "Annual payroll growth slowed" in result["assessment"]
    assert "Payrolls fell" not in result["assessment"]
    assert "liquid savings" not in result["actions"][0]
    rows[5]["status"] = "stale"
    incomplete = economic_synthesis(rows)
    assert "Incomplete labor data" in incomplete["assessment"]
    assert "Labor" in incomplete["coverage"]


def test_credit_divergence_is_visible_in_the_headline():
    rows = readings()
    rows[-2]["change_3m"] = -.6
    rows[-1]["value"] = -20
    result = economic_synthesis(rows)
    assert "credit markets disagree" in result["assessment"]
    assert "easier standards" in result["assessment"]
