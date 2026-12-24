"""
tools/newsapi_tool.py
──────────────────────
NewsAPI retrieval (no LangChain tool decorator)
"""

import requests

from config.settings import (
    ARTICLE_MAX_CHARS,
    MAX_ARTICLES_PER_SOURCE,
    NEWS_API_KEY,
    REQUEST_TIMEOUT,
)
from utils.cache import cache_get, cache_set
from utils.text import clean_html, truncate


def _fetch_newsapi(query: str, page_size: int = MAX_ARTICLES_PER_SOURCE) -> list[dict]:
    if not NEWS_API_KEY:
        return []

    cache_key = f"newsapi::{query}::{page_size}"
    cached = cache_get(cache_key)
    if cached is not None:
        return cached

    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": page_size,
    }

    try:
        resp = requests.get(
            url,
            params=params,
            headers={"X-Api-Key": NEWS_API_KEY},
            allow_redirects=False,
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, ValueError):
        return []

    articles = []
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("articles"), list)
        or data.get("status") == "error"
    ):
        return []
    for item in data.get("articles", []):
        if not isinstance(item, dict) or not isinstance(item.get("title"), str):
            continue
        body = clean_html(str(item.get("content") or item.get("description") or ""))
        articles.append(
            {
                "title": item.get("title", "Untitled"),
                "url": item.get("url", ""),
                "source": (
                    item["source"] if isinstance(item.get("source"), dict) else {}
                ).get("name", "NewsAPI"),
                "published_at": item.get("publishedAt", ""),
                "body": truncate(body, ARTICLE_MAX_CHARS),
            }
        )

    if articles:
        cache_set(cache_key, articles)
    return articles


def fetch_newsapi_structured(query: str) -> list[dict]:
    """Public helper for pipeline use (returns raw dicts)."""
    return _fetch_newsapi(query)
