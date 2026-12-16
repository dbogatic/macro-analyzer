"""Recent, source-linked macro and geopolitical news via NewsAPI.

News is untrusted contextual evidence, never a source of FRED values or an
automatic adjustment to the deprecated heuristic scenario engine.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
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
    if len(query) > 500:
        query = MACRO_KEYWORDS
    connection = client if client is not None else NewsApiClient(api_key=api_key)
    try:
        response = connection.get_everything(
            q=query, language="en", sort_by="publishedAt",
            from_param=(now - timedelta(days=7)).date().isoformat(),
            page_size=min(100, max(30, limit * 3)),
        )
        if response.get("status") != "ok":
            raise ValueError("NewsAPI returned non-success status")
    except Exception as exc:
        # Do not leak provider request URLs or credentials.
        raise RuntimeError(
            f"News retrieval unavailable ({type(exc).__name__})"
        ) from None
    return normalize_headlines(
        response.get("articles") or [], now=now, days=7, limit=limit,
    )
