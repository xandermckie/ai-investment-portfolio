from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from urllib.parse import urlencode

import httpx

from aegis.config import Settings


def fetch_events(settings: Settings, limit: int = 20) -> list[dict[str, Any]]:
    events = _fetch_gdelt(limit=limit)
    if settings.finnhub_api_key:
        events.extend(_fetch_finnhub(settings.finnhub_api_key, limit=min(10, limit)))
    events.sort(key=lambda item: item.get("published_at") or "", reverse=True)
    return events[:limit]


def _fetch_gdelt(limit: int) -> list[dict[str, Any]]:
    query = urlencode(
        {
            "query": '("federal reserve" OR inflation OR tariff OR "stock market" OR "oil prices")',
            "mode": "ArtList",
            "maxrecords": str(limit),
            "format": "json",
            "timespan": "2d",
            "sort": "DateDesc",
        }
    )
    url = f"https://api.gdeltproject.org/api/v2/doc/doc?{query}"
    try:
        response = httpx.get(url, timeout=20.0)
        response.raise_for_status()
        payload = response.json()
    except (httpx.HTTPError, ValueError):
        return []
    articles = payload.get("articles") if isinstance(payload, dict) else None
    if not isinstance(articles, list):
        return []
    events: list[dict[str, Any]] = []
    for article in articles:
        if not isinstance(article, dict):
            continue
        seendate = str(article.get("seendate") or "")
        published = _parse_gdelt_date(seendate)
        events.append(
            {
                "id": str(article.get("url") or article.get("title") or published),
                "headline": str(article.get("title") or "Untitled"),
                "source": str(article.get("domain") or "GDELT"),
                "url": article.get("url"),
                "published_at": published,
            }
        )
    return events


def _fetch_finnhub(api_key: str, limit: int) -> list[dict[str, Any]]:
    url = "https://finnhub.io/api/v1/news"
    try:
        response = httpx.get(
            url,
            params={"category": "general", "token": api_key},
            timeout=15.0,
        )
        response.raise_for_status()
        payload = response.json()
    except (httpx.HTTPError, ValueError):
        return []
    if not isinstance(payload, list):
        return []
    events: list[dict[str, Any]] = []
    for article in payload[:limit]:
        if not isinstance(article, dict):
            continue
        ts = article.get("datetime")
        published = (
            datetime.fromtimestamp(int(ts), tz=UTC).isoformat()
            if isinstance(ts, (int, float))
            else datetime.now(UTC).isoformat()
        )
        events.append(
            {
                "id": str(article.get("id") or article.get("url") or published),
                "headline": str(article.get("headline") or "Untitled"),
                "source": str(article.get("source") or "Finnhub"),
                "url": article.get("url"),
                "published_at": published,
            }
        )
    return events


def _parse_gdelt_date(value: str) -> str:
    if len(value) >= 14 and value[:8].isdigit():
        try:
            parsed = datetime.strptime(value[:14], "%Y%m%d%H%M%S").replace(tzinfo=UTC)
            return parsed.isoformat()
        except ValueError:
            pass
    return datetime.now(UTC).isoformat()
