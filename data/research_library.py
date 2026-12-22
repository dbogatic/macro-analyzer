"""Original reading notes on dated public sources, selected by observed series."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Study:
    topic: str
    published: str
    publisher: str
    title: str
    url: str
    series: tuple[str, ...]
    note: str


LIBRARY = (
    Study(
        "Job finding", "2025-04-14", "San Francisco Fed",
        "Assessing the Recent Rise in Unemployment",
        "https://www.frbsf.org/research-and-insights/publications/economic-letter/2025/04/assessing-recent-rise-in-unemployment/",
        ("CCSA", "PAYEMS", "AWHAETP", "UNRATE"),
        "Job seekers can take longer to find work even without a surge in layoffs. Check transitions "
        "from unemployment to employment.",
    ),
    Study(
        "Unemployment insurance", "2023-08-17", "St. Louis Fed",
        "Unemployment claims, the original high-frequency economic indicator",
        "https://fred.stlouisfed.org/blog/2023/08/unemployment-claims-the-original-high-frequency-economic-indicator/",
        ("ICSA", "CCSA"),
        "New filings measure entries into the claims process. Continued claims count people still "
        "claiming benefits and cover only part of unemployment.",
    ),
    Study(
        "Hiring and layoffs", "2026-08-04", "Cleveland Fed",
        "The “Low-Hire, Low-Fire” Labor Market",
        "https://www.clevelandfed.org/publications/economic-commentary/2026/ec-202617-the-low-hire-low-fire-labor-market",
        ("CCSA", "PAYEMS", "AWHAETP"),
        "Hiring and layoffs can both be low. A longer-term decline in turnover is another possible "
        "explanation. Check hires, quits and layoffs together.",
    ),
    Study(
        "Worker turnover", "2023-03-08", "BLS",
        "Job Openings and Labor Turnover Survey News Release - 2023 M01 Results",
        "https://www.bls.gov/news.release/archives/jolts_03082023.htm",
        ("PAYEMS", "AWHAETP", "UNRATE"),
        "Net payroll changes can hide offsetting hires and separations. Compare the two flows in the "
        "same month.",
    ),
    Study(
        "Recovery", "2009-06-05", "San Francisco Fed",
        "Jobless Recovery Redux?",
        "https://www.frbsf.org/research-and-insights/publications/economic-letter/2009/06/jobless-recovery/",
        ("UNRATE", "PAYEMS"),
        "After a downturn, fewer layoffs alone may leave unemployment elevated. Check job finding "
        "and involuntary part-time work.",
    ),
    Study(
        "Credit premiums", "2016-04-08", "Federal Reserve Board",
        "Recession Risk and the Excess Bond Premium",
        "https://www.federalreserve.gov/econresdata/notes/feds-notes/2016/recession-risk-and-the-excess-bond-premium-20160408.html",
        ("BAMLH0A0HYM2", "BAMLC0A0CM"),
        "Spreads can reflect expected defaults and changes in investor risk appetite. The observed "
        "spread alone cannot separate them.",
    ),
    Study(
        "Bank lending", "2024-05-06", "San Francisco Fed",
        "Economic Effects of Tighter Lending by Banks",
        "https://www.frbsf.org/research-and-insights/publications/economic-letter/2024/05/economic-effects-of-tighter-lending-by-banks/",
        ("DRTSCILM",),
        "Banks may tighten as borrowers become riskier. Check loan demand before attributing slower "
        "lending to a reduction in credit supply.",
    ),
    Study(
        "Inflation expectations", "2011-06-20", "San Francisco Fed",
        "TIPS Liquidity, Breakeven Inflation, and Inflation Expectations",
        "https://www.frbsf.org/research-and-insights/publications/economic-letter/2011/06/tips-liquidity-breakeven-inflation-expectations/",
        ("T10YIE", "PCEPILFE"),
        "Differences in bond liquidity can move breakeven rates. A change in market compensation "
        "need not imply the same change in expected inflation.",
    ),
    Study(
        "Oil prices", "2022-11-30", "San Francisco Fed",
        "Oil Shocks when Interest Rates Are at the Zero Lower Bound",
        "https://www.frbsf.org/research-and-insights/publications/economic-letter/2022/11/oil-shocks-when-interest-rates-are-at-zero-lower-bound/",
        ("DCOILBRENTEU", "DCOILWTICO"),
        "Oil prices respond to both supply and demand. Compare production and consumption before "
        "assigning a cause.",
    ),
    Study(
        "Fuel and spending", "2016-04-18", "San Francisco Fed",
        "The Elusive Boost from Cheap Oil",
        "https://www.frbsf.org/research-and-insights/publications/economic-letter/2016/04/elusive-boost-from-cheap-oil-consumer-spending/",
        ("GASREGW",),
        "Households may save a windfall from cheaper fuel if they expect prices to rebound. Check "
        "spending before inferring a demand boost.",
    ),
    Study(
        "Household demand", "2023-05-08", "San Francisco Fed",
        "The Rise and Fall of Pandemic Excess Savings",
        "https://www.frbsf.org/research-and-insights/publications/economic-letter/2023/05/rise-and-fall-of-pandemic-excess-savings/",
        ("PCEC96", "DSPIC96"),
        "Households can spend accumulated savings. A gap between spending and income growth alone "
        "cannot establish how purchases were financed.",
    ),
    Study(
        "Mortgage pricing", "2023-04-04", "Dallas Fed",
        "Interest rate volatility contributed to higher mortgage rates in 2022",
        "https://www.dallasfed.org/research/economics/2023/0404",
        ("MORTGAGE30US",),
        "Interest rate volatility can raise the cost of the borrower’s option to refinance. Mortgage "
        "rates can then diverge from Treasury yields.",
    ),
    Study(
        "Financial conditions", "2023-02-06", "San Francisco Fed",
        "Financial Market Conditions during Monetary Tightening",
        "https://www.frbsf.org/research-and-insights/publications/economic-letter/2023/02/financial-market-conditions-during-monetary-tightening/",
        ("NFCI", "DGS10"),
        "Markets can respond to expected policy changes before a rate decision. Check the timing of "
        "guidance and market moves.",
    ),
)


def retrieve_research(briefing: dict, as_of: date) -> list[dict]:
    """Use the existing threshold screen. Keep a dated snapshot, including matching series."""
    moves = {}
    for row in briefing["changes"]:
        if (row["multiple"] or 0) < 1:
            continue
        try:
            observed = date.fromisoformat(row["date"])
        except (TypeError, ValueError):
            continue
        if observed <= as_of:
            moves[row["series_id"]] = observed.isoformat()

    leads = {item["series_id"] for item in briefing["findings"]}
    ranked = []
    for study in LIBRARY:
        # No intraday publication times. Exclude the preparation day conservatively.
        if date.fromisoformat(study.published) >= as_of:
            continue
        matches = {code: moves[code] for code in study.series if code in moves}
        if matches:
            # Multiple matching observations first, then featured indicators.
            # Stable ties follow editorial order in the catalog.
            rank = (len(matches), len(leads.intersection(matches)))
            ranked.append((rank, {
                "topic": study.topic, "published": study.published, "publisher": study.publisher,
                "title": study.title, "url": study.url, "note": study.note, "matches": matches,
            }))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [entry for _, entry in ranked[:4]]


def research_markdown(notes: list[dict], *, short: bool = False) -> str:
    if not notes:
        return ""
    lines = ["These studies explain possible mechanisms. They cannot establish what caused this report’s changes."]
    for item in notes[:2 if short else 4]:
        series = ", ".join(item["matches"])
        lines.append(
            f"- **{item['topic']}** ({series}) — {item['note']} "
            f"[{item['publisher']} · {item['published']}]({item['url']})"
        )
    return "\n\n".join(lines)
