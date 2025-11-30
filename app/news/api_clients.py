from __future__ import annotations

from datetime import datetime
from typing import Any

import requests
from flask import current_app


def _parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def fetch_newsapi_top_headlines(query: str | None = None, page_size: int = 50) -> list[dict[str, Any]]:
    api_key = current_app.config["NEWSAPI_KEY"]
    url = "https://newsapi.org/v2/top-headlines"
    params: dict[str, Any] = {"language": "en", "pageSize": page_size}
    if query:
        params["q"] = query

    resp = requests.get(url, params=params, headers={"X-Api-Key": api_key}, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    articles: list[dict[str, Any]] = []
    for item in data.get("articles", []):
        articles.append(
            {
                "external_id": item.get("url"),
                "source": (item.get("source") or {}).get("name"),
                "title": item.get("title"),
                "description": item.get("description"),
                "url": item.get("url"),
                "image_url": item.get("urlToImage"),
                "published_at": _parse_datetime(item.get("publishedAt")),
                "category": None,
                "language": "en",
            }
        )
    return articles


def fetch_gnews_top_headlines(query: str | None = None, max_results: int = 50) -> list[dict[str, Any]]:
    api_key = current_app.config["GNEWS_KEY"]
    url = "https://gnews.io/api/v4/top-headlines"
    params: dict[str, Any] = {"lang": "en", "max": max_results, "token": api_key}
    if query:
        params["q"] = query

    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    articles: list[dict[str, Any]] = []
    for item in data.get("articles", []):
        articles.append(
            {
                "external_id": item.get("url"),
                "source": (item.get("source") or {}).get("name"),
                "title": item.get("title"),
                "description": item.get("description"),
                "url": item.get("url"),
                "image_url": item.get("image"),
                "published_at": _parse_datetime(item.get("publishedAt")),
                "category": item.get("topic"),
                "language": item.get("language", "en"),
            }
        )
    return articles
