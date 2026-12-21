"""Recent, source-linked macro and geopolitical news via NewsAPI.

News is untrusted contextual evidence, never a source of FRED values or an
automatic adjustment to the deprecated heuristic scenario engine.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import re
from urllib.parse import urlsplit

from newsapi import NewsApiClient

from data.loaders.news_loader import MACRO_KEYWORDS


def _timestamp(value: str) -> datetime | None:
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            return None
        return dt.astimezone(timezone.utc)
    except (ValueError, TypeError):
        return None


def normalize_headlines(
    articles: list[dict], *, now: datetime | None = None,
    days: int = 7, limit: int = 12,
) -> list[dict]:
    """Normalize, time-filter, and deduplicate published news articles."""
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    cutoff = now - timedelta(days=days)
    output: list[dict] = []
    seen: set[str] = set()
    for article in articles:
        if not isinstance(article, dict):
            continue
        title = str(article.get("title") or "").strip()
        url = str(article.get("url") or "").strip()
        published = _timestamp(article.get("publishedAt"))
        publisher = str((article.get("source") or {}).get("name") or "").strip()
        parsed = urlsplit(url)
        if (
            not title or title in {"[Removed]", "Removed"} or
            not publisher or not url or parsed.scheme not in {"http", "https"} or
            not parsed.netloc or published is None or
            published < cutoff or published > now + timedelta(minutes=5)
        ):
            continue
        identity = parsed.scheme + "://" + parsed.netloc + parsed.path
        if identity in seen:
            continue
        seen.add(identity)
        output.append({
            "title": title[:350],
            "source": publisher[:100],
            "published": published.date().isoformat(),
            "published_at": published.isoformat(),
            "url": url,
            "description": str(article.get("description") or "")[:400],
        })
    output.sort(key=lambda item: item["published_at"], reverse=True)
    output = output[:limit]
    for idx, item in enumerate(output, start=1):
        item["id"] = f"N{idx}"
    return output


_COMMENTARY = re.compile(
    r"^\s*(?:opinion|editorial|commentary|op-ed|column|perspective)\s*[:|—-]|"
    r"\b(?:stocks? to (?:buy|own|sell)|gift guide|box office|price prediction)\b", re.I
)

_TOPICS = re.compile(
    r"\b(?:federal reserve|fed rates?|interest rates?|inflation|recession|gdp|"
    r"payrolls?|unemployment|jobless claims|yield curve|treasury yields?|"
    r"credit spreads?|bank failures?|liquidity crisis|default|central banks?|"
    r"crude|oil|gasoline|natural gas|opec|refiner(?:y|ies)|pipelines?|tankers?|"
    r"hormuz|red sea|shipping|ports?|blockade|supply chains?|sanctions?|"
    r"tariffs?|trade war|export controls?|layoffs?|plant closures?|semiconductors?|grid outage|cyberattacks?)\b", re.I
)


# Candidate selection only. A physical incident can merit review even when
# there is too little evidence to classify its severity or economic effects.
_ASSETS = {
    "Shipping": re.compile(r"\b(?:tankers?|vessels?|cargo ships?|shipping lanes?|ports?|straits?|canal|hormuz)\b", re.I),
    "Energy supply": re.compile(r"\b(?:pipelines?|refiner(?:y|ies)|oilfields?|oil terminals?|gas terminals?|power grid)\b", re.I),
    "Production": re.compile(r"\b(?:factories|factory|chip plants?|semiconductor plants?|manufacturing plants?)\b", re.I),
}
_INCIDENT = re.compile(
    r"\b(?:hit (?:by )?(?:a |sea )?mines?|str(?:uck|ike) (?:a )?mines?|damaged|"
    r"attacked|sunk|seized|explosions?|outages?|shutdowns?|shut down|halts?|halted|"
    r"blockades?|blocked|closures?|closed|suspended|supply interruption|rerouted)\b", re.I
)
_DISPUTED = re.compile(
    r"\b(?:no|not|never|den(?:y|ies|ied)|false|hoax|ruled out|averted|avoided|"
    r"drill|simulation|exercise|fictional|could|might|would|possible|proposed|plans? to)\b", re.I
)


def physical_incident(article: dict) -> str | None:
    """Require an asset and incident in the same non-hypothetical excerpt."""
    if _COMMENTARY.search(article["title"]):
        return None
    if _DISPUTED.search(article["title"]):
        return None
    for field in ("title", "description"):
        for sentence in re.split(r"[.!?]\s+", article.get(field) or ""):
            if _DISPUTED.search(sentence) or not _INCIDENT.search(sentence):
                continue
            for channel, pattern in _ASSETS.items():
                if pattern.search(sentence):
                    return channel
    return None


def _rank_news(items: list[dict], keywords: list[str], limit: int) -> list[dict]:
    """Rank before truncation. Newest first within each relevance tier."""
    ranked = []
    for article in items:
        title = article["title"]
        if _COMMENTARY.search(title):
            continue
        text = title + " " + article["description"]
        custom = any(re.search(r"\b" + re.escape(k) + r"\b", text, re.I) for k in keywords)
        score = (8 * bool(physical_incident(article)) + 4 * custom
                 + 2 * bool(_TOPICS.search(title)) + bool(_TOPICS.search(text)))
        if score:
            ranked.append((score, article))
    seen = set()
    result = []
    for _, article in sorted(ranked, key=lambda pair: -pair[0]):
        title = re.sub(r"\W+", " ", article["title"].casefold()).strip()
        if title in seen:
            continue
        seen.add(title)
        result.append({**article, "id": f"N{len(result) + 1}"})
        if len(result) >= limit:
            break
    return result


def fetch_recent_news(
    api_key: str, *, keywords: list[str] | None = None,
    now: datetime | None = None, client=None, limit: int = 12,
) -> list[dict]:
    """Fetch at most seven-day-old news; surface failure to the caller.

    Retain original dates, publishers and article URLs. A missing/blocked feed
    must NOT be translated into a 'None' shock classification.
    """
    if not api_key:
        raise ValueError("NEWSAPI_KEY is not configured")
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    sanitized = [
        " ".join(term.strip().split())[:60]
        for term in (keywords or [])[:3]
        if term.strip()
    ]
    extra = " OR ".join(f'"{term}"' for term in sanitized)
    query = MACRO_KEYWORDS + (" OR " + extra if extra else "")
    for keyword in ("tanker", "pipeline", "refinery", "port closure", "semiconductor"):
        candidate = f'{query} OR "{keyword}"'
        if len(candidate) <= 500:
            query = candidate
    if len(query) > 500:
        query = MACRO_KEYWORDS
    connection = client if client is not None else NewsApiClient(api_key=api_key)
    try:
        response = connection.get_everything(
            q=query, language="en", sort_by="publishedAt",
            from_param=(now - timedelta(days=7)).date().isoformat(),
            page_size=100,
        )
        if response.get("status") != "ok":
            raise ValueError("NewsAPI returned non-success status")
    except Exception as exc:
        # Do not leak provider request URLs or credentials.
        raise RuntimeError(
            f"News retrieval unavailable ({type(exc).__name__})"
        ) from None
    candidates = normalize_headlines(
        response.get("articles") or [], now=now, days=7, limit=100,
    )
    return _rank_news(candidates, sanitized, limit) if limit > 0 else []
