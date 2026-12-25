from unittest.mock import Mock

import pytest
import requests
from streamlit.testing.v1 import AppTest

from agents import pipeline as p
from tools import newsapi_tool as news
from utils.cache import cache_get, cache_set


@pytest.mark.parametrize("q", ["", "   ", "123", "!?", "a"])
def test_invalid(q):
    with pytest.raises(ValueError):
        p.run_pipeline(q)


@pytest.mark.parametrize("n", [0, 1, 3, 21])
def test_articles(n, monkeypatch):
    rows = [
        dict(
            title=f"Climate change {i}",
            source=None,
            published_at=None,
            sentiment=None,
            url="javascript:alert(1)",
        )
        for i in range(n)
    ]
    monkeypatch.setattr(p, "fetch_gnews_structured", lambda q: rows + [None, {}])
    monkeypatch.setattr(p.cfg, "NEWS_API_KEY", "")
    monkeypatch.setattr(p.cfg, "GROQ_API_KEY", "")
    r = p.run_pipeline("climate change", "groq")
    assert len(r["articles"]) == len(r["sources"]) == min(n, 15)
    assert all(
        not a["url"] and a["sentiment"]["label"] == "Neutral" for a in r["articles"]
    )


def test_cache():
    cache_set("test", [1])
    cache_get("test").append(2)
    assert cache_get("test") == [1] and cache_get("test", 0) is None


@pytest.mark.parametrize(
    "engine,response",
    [
        ("groq", {"choices": [{"message": {"content": "Evidence [1]"}}]}),
        (
            "gemini",
            {"candidates": [{"content": {"parts": [{"text": "Evidence [1]"}]}}]},
        ),
    ],
)
def test_ai(engine, response, monkeypatch):
    monkeypatch.setattr(p.cfg, engine.upper() + "_API_KEY", "test")
    post = Mock()
    monkeypatch.setattr(requests, "post", post)
    articles = [p.normalize({"title": "Renewable energy"})]
    post.return_value.json.return_value = response
    assert p.summarize("energy", articles, engine)[0] == "Evidence [1]"
    post.return_value.json.return_value = {}
    assert "unavailable" in p.summarize("energy", articles, engine)[1]
    post.side_effect = requests.Timeout()
    assert "unavailable" in p.summarize("energy", articles, engine)[1]


def test_failure(monkeypatch):
    monkeypatch.setattr(news, "NEWS_API_KEY", "test")
    get = Mock()
    monkeypatch.setattr(requests, "get", get)
    get.return_value.json.return_value = {"articles": 42}
    get.return_value.text = "<broken"
    assert news.fetch_newsapi_structured("bad") == p.fetch_gnews_structured("bad") == []
    get.side_effect = requests.Timeout()
    assert not p.run_pipeline("bad feed")["articles"]


def test_ui(monkeypatch):
    monkeypatch.setattr(requests, "get", Mock(side_effect=requests.Timeout()))
    app = AppTest.from_file("app.py", default_timeout=20).run()
    for q in ["", "123", "water pollution"]:
        app.text_input[0].set_value(q)
        app.button[0].click().run()
        assert app.warning and not app.exception


def test_ranking(monkeypatch):
    monkeypatch.setattr(
        p,
        "fetch_gnews_structured",
        lambda q: [dict(title="Climate policy"), dict(title="Climate change")],
    )
    monkeypatch.setattr(p.cfg, "NEWS_API_KEY", "")
    monkeypatch.setattr(p.cfg, "GROQ_API_KEY", "")
    assert (
        p.run_pipeline("climate change", "groq")["articles"][0]["title"]
        == "Climate change"
    )


def test_rss(monkeypatch):
    get = Mock()
    get.return_value.text = "<rss><channel><item><title>Clean energy - Daily</title><description>Clean energy&amp;nbsp;Daily</description><source>Daily</source></item></channel></rss>"
    monkeypatch.setattr(requests, "get", get)
    row = p.fetch_gnews_structured("entity regression")[0]
    assert row["title"] == "Clean energy" and row["body"] == ""


def test_colors():
    from appearance import PALETTES, contrast

    for palette in PALETTES.values():
        assert min(contrast(a, b) for a in palette[:2] for b in palette[2:]) >= 4.5


def test_session_and_generated_view(monkeypatch):
    get = Mock(
        return_value=[
            dict(
                title="Water pollution study",
                source="Test",
                published_at="20260101T120000Z",
            )
        ]
    )
    monkeypatch.setattr(p, "fetch_gnews_structured", get)
    monkeypatch.setattr(p.cfg, "NEWS_API_KEY", "")
    monkeypatch.setattr(p.cfg, "GROQ_API_KEY", "test")
    post = Mock()
    post.return_value.json.return_value = {
        "choices": [{"message": {"content": "Test answer [1]"}}]
    }
    monkeypatch.setattr(requests, "post", post)
    app = AppTest.from_file("app.py", default_timeout=20).run()
    app.radio[1].set_value("Groq")
    app.text_input[0].set_value("water pollution")
    app.button[0].click().run()
    assert len(app.tabs) == 5 and not app.exception
    assert app.session_state["report"]["summary"] == "Test answer [1]"
    assert len(app.session_state["report"]["articles"]) == 1
    for mode in ["Dark Mode", "Custom Theme"]:
        app.radio[0].set_value(mode).run()
        assert len(app.tabs) == 5 and not app.exception
    app.color_picker[0].set_value("#172344").run()
    assert app.warning and post.call_count == 1 and get.call_count == 4


def test_provider_schema(monkeypatch):
    get = Mock()
    monkeypatch.setattr(requests, "get", get)
    monkeypatch.setattr(news, "NEWS_API_KEY", "test")
    get.return_value.json.return_value = {
        "articles": [
            None,
            {
                "title": "Energy study",
                "source": None,
                "publishedAt": "2026-01-01T12:00:00Z",
            },
        ]
    }
    assert news.fetch_newsapi_structured("schema")[0]["source"] == "NewsAPI"
    assert p.normalize(news.fetch_newsapi_structured("schema")[0])[
        "published_at"
    ].startswith("2026-01-01")


@pytest.mark.parametrize(
    "key, expected", [("", {"Google News"}), ("test", {"Google News", "NewsAPI"})]
)
def test_enabled_feeds(monkeypatch, key, expected):
    monkeypatch.setattr(p.cfg, "NEWS_API_KEY", key)
    rss, api = Mock(return_value=[]), Mock(return_value=[])
    monkeypatch.setattr(p, "fetch_gnews_structured", rss)
    monkeypatch.setattr(p, "fetch_newsapi_structured", api)
    result = p.run_pipeline("air pollution")
    assert set(result["feeds"]) == expected
    assert rss.call_count == 4 and api.call_count == int(bool(key))


def test_article_links(monkeypatch):
    from unittest.mock import Mock

    get = Mock()
    monkeypatch.setattr(requests, "get", get)
    get.return_value.text = '<rss><channel><item><title>Water pollution</title><link>https://news.google.com/rss/articles/abc</link><source url="https://daily.example/">Daily</source></item></channel></rss>'
    article = p.normalize(p.fetch_gnews_structured("publisher regression")[0])
    assert article["url"] == "" and article["publisher_url"] == "https://daily.example/"
    assert not p.publisher_link("javascript:alert(1)")
    assert not p.publisher_link("https://www.google.com/sorry/index")
    assert not p.publisher_link("https://news.google.com@other.example/")


def test_prefer_matching_direct_link(monkeypatch):
    monkeypatch.setattr(p.cfg, "NEWS_API_KEY", "test")
    monkeypatch.setattr(p.cfg, "GROQ_API_KEY", "")
    monkeypatch.setattr(
        p,
        "fetch_gnews_structured",
        lambda q: [
            dict(title="Air pollution", url="https://news.google.com/rss/articles/foo")
        ],
    )
    monkeypatch.setattr(
        p,
        "fetch_newsapi_structured",
        lambda q: [dict(title="Air pollution!", url="https://daily.example/story")],
    )
    result = p.run_pipeline("air pollution", "groq")
    assert [a["url"] for a in result["articles"]] == ["https://daily.example/story"]
