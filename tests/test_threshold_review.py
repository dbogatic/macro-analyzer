"""Verify reader explanations, historical comparisons, and complete signal coverage."""
from itertools import accumulate

import pandas as pd
import pytest

from data.geopolitical_loader import GPR_SERIES, _spec
from data.monitor_indicators import INDICATORS
from data.reader_briefing import briefing_markdown, reader_briefing
from data.threshold_review import additional_markdown, benchmark_markdown
from data.trend_analysis import LIMITS, material_changes
from llm.evidence_shock import unassessed
from llm.monitor_report import build_monitor_evidence, deterministic_report


SPECS = {s.series_id: s for s in INDICATORS}
SPECS.update({key.upper(): _spec(key, label, notes) for key, label, _, notes in GPR_SERIES})


def row(code, move, prior=0, history=None):
    spec = SPECS[code]
    return dict(vars(spec), value=10, change_3m=move, prior_change_3m=prior,
                observation_date="2026-12-01", status="available",
                source_url=spec.source_url, quarter_closes=history or {})


def closes(moves):
    dates = pd.period_range(end="2026Q2", periods=len(moves) + 1, freq="Q")
    return dict(zip(map(str, dates), accumulate(moves, initial=0)))


@pytest.mark.parametrize("mode", ["short", "long"])
def test_four_secondary_moves_include_credit_and_one_oil_interpretation(mode):
    data = [row("DCOILBRENTEU", -47.47, 46.44), row("OIL_GPR", -372.98, -288.43),
            row("DCOILWTICO", -29.29, 22.37), row("BAMLC0A0CM", .19, history=closes([.2]*10))]
    briefing = reader_briefing(data)
    text = briefing_markdown(briefing)
    assert text.count("**Oil and disruption coverage**") == 1
    assert "Brent and WTI both fell" in text and "News coverage of oil disruptions fell" in text
    assert "Oil disruption news index" in text and "±40.00 index points | 9.32×" in text
    assert "±10.00 USD/barrel | 4.75×" in text and "±10.00 USD/barrel | 2.93×" in text
    assert "Turned lower" in text and "Fell again" in text
    assert "Investment-grade corporate spread" in text and "+19 bp" in text
    assert "±15 bp | 1.27× | — | Only 10/20 quarters" in text
    report = deterministic_report(build_monitor_evidence(data, [], unassessed("No news")), mode)
    assert text in report


def test_splits_and_missing_data_do_not_imply_a_shared_oil_move():
    data = [row("DCOILWTICO", 12), row("DCOILBRENTEU", -15), row("OIL_GPR", -80)]
    data[-1]["status"] = "stale"
    text = briefing_markdown(reader_briefing(data))
    assert "opposite directions" in text and "News coverage of oil disruptions fell" not in text
    data[0]["change_3m"] = None
    text = briefing_markdown(reader_briefing(data))
    assert "opposite directions" not in text and "WTI" not in text


def test_cutoff_uses_absolute_observed_order_statistics_and_includes_ties_in_count():
    history = closes([-1]*20 + list(range(-1, -21, -1)))
    item, = material_changes([row("DCOILBRENTEU", 15, history=history)])
    old, recent = item["history"]
    assert old["p75"] == 1 and recent["p75"] == 15
    assert recent["above_earlier_p75"] == 19
    assert not recent["above_p75"] and recent["at_least_as_large"] == 6
    assert "30% (6/20)" in additional_markdown([item])
    assert "19/20" in benchmark_markdown([item])
    history["2026Q3"] = 10000
    history["2026Q4"] = 20000
    assert material_changes([row("DCOILBRENTEU", -15, history=history)])[0]["history"] == item["history"]


@pytest.mark.parametrize("n", [15, 16])
def test_coverage_boundary_and_no_earlier_block(n):
    item, = material_changes([row("GASREGW", .25, history=closes([.25]*n))])
    assert ("p75" in item["history"][1]) == (n == 16)
    assert not benchmark_markdown([item])


def test_all_qualifying_moves_visible_including_unfeatured_leads():
    rows = [row(code, limit) for code, limit in LIMITS.items()]
    result = reader_briefing(rows)
    assert len(result["findings"]) == 3 and len(result["additional"]) == 22
    extra = additional_markdown(result["additional"])
    assert extra.count("1.00×") == 22
    assert "Other moves worth reviewing" not in briefing_markdown(reader_briefing([row("ICSA", 1)]))


@pytest.mark.parametrize("moves,expected", [
    ([5] * 18 + [10, -12], "10% (2/20)"),
    ([5] * 16 + [10] * 4, "20% (4/20)"),
    ([5] * 15 + [-10], "6.25% (1/16)"),
    ([5] * 20, "0% (0/20)"),
    ([10] * 20, "100% (20/20)"),
    ([5] * 15, "Only 15/20 quarters"),
])
def test_reader_table_explains_frequency_using_observed_quarters(moves, expected):
    data = [row("DCOILBRENTEU", -10, history=closes(moves))]
    text = briefing_markdown(reader_briefing(data))
    assert ("| Indicator | 3-Month Change | Materiality Threshold | Threshold Multiple | "
            "Historical 75th Percentile | Historical Frequency |") in text
    assert f"| {expected} |\n\n**Methodology**" in text
    assert text.count("**Methodology**") == 1
    assert text.index("**Methodology**") < text.index("**Oil and disruption coverage**")
