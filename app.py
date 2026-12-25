import re
from collections import Counter
from html import escape as e
from urllib.parse import urlencode

import pandas as pd
import streamlit as st

from agents.pipeline import run_pipeline, valid
from appearance import theme
from config import settings

st.set_page_config(page_title="EcoAI · Environmental intelligence", layout="wide")
theme()
engine = st.sidebar.radio(
    "AI engine", ["Groq", "Gemini"], index=int(settings.LLM_BACKEND == "gemini")
).lower()
st.sidebar.write("Engine changes apply to the next search.")
st.sidebar.divider()
st.sidebar.write("Google News" + (" · NewsAPI" if settings.NEWS_API_KEY else ""))
st.sidebar.write("Successful feeds are cached for 20 minutes.")


def card(content):
    return f'<div class="eco">{content}</div>'


def grid(items):
    st.html('<div class="grid">' + "".join(card(x) for x in items) + "</div>")


def chart(title, counts):
    if not counts:
        st.write(title + " · No data")
        return
    peak = max(max(counts.values()), 1)
    bars = "".join(
        f'<div><b style="float:right">{n}</b>{e(str(k))}</div><div class="track"><div style="width:{100 * n / peak}%"></div></div>'
        for k, n in counts.items()
    )
    st.html(card(f"<strong>{title}</strong>" + bars))


def article(a, i, full=False):
    def anchor(url, label):
        return f'<a href="{e(url)}" target="_blank" rel="noopener noreferrer">{label} ↗</a>'

    if a["url"]:
        link = anchor(a["url"], "Read article")
    else:
        publisher = a.get("publisher_url")
        query = f'"{a["title"]}" {a["source"]}'
        search = "https://www.bing.com/search?" + urlencode({"q": query})
        link = anchor(search, "Search headline on Bing")
        if publisher:
            link += " · " + anchor(publisher, "Publisher homepage")
    text = f'<div class="meta">[{i}] · {e(a["source"])} · {a["published_at"][:10] or "Undated"} · {a["sentiment"]["label"]}</div><strong>{e(a["title"])}</strong>'
    if full and a["body"]:
        text += e(a["body"][:800]) + "<br>"
    st.html(card(text + link))


st.html("""
<style>
.eco-banner{padding:clamp(22px,4vw,34px);border-radius:17px;background:linear-gradient(110deg,#0b301e,#16452f);border:1px solid #22633e}
.eco-banner h1{margin:0;padding:0;font:700 clamp(38px,5vw,48px)/1.25 Georgia,serif;color:#79de9f!important}
.eco-banner span{font:normal .76em "Segoe UI Emoji",sans-serif;margin-right:16px}
.eco-banner div{color:#a9dfbc;font-size:16px;line-height:1.55;margin-top:5px}
</style>
<div class="eco-banner"><h1><span aria-hidden="true">🌿</span>EcoAI</h1>
<div>Environmental Intelligence Agent · Live News · Multi-Source Analysis</div></div>
""")
with st.form("search"):
    q = st.text_input(
        "Topic or question", placeholder="Try air pollution in Delhi", max_chars=250
    ).strip()
    submit = st.form_submit_button("Analyse", type="primary")
if submit:
    st.session_state.pop("report", None)
    if not valid(q):
        st.warning("Enter an environmental topic using words.")
    else:
        with st.spinner("Checking news feeds and analysing coverage…"):
            st.session_state.report = run_pipeline(q, engine)
r = st.session_state.get("report")
if not r:
    if not submit:
        grid(
            [
                "<strong>" + k + "</strong>" + v
                for k, v in [
                    ("Air & water", "Track pollution and public health"),
                    ("Climate & forests", "Explore climate change and deforestation"),
                    ("Energy", "Compare renewable energy coverage"),
                ]
            ]
        )
    st.stop()
articles = r["articles"]
tr = r["trend_report"]
ins = r["insight_report"]
st.html(
    f'<div class="meta">Results for <b>{e(r["question"])}</b> · {r["elapsed_ms"] / 1000:.1f} s · {r["mode"]}</div>'
)
with st.expander("Query Strategy"):
    st.html(
        " ".join(
            f'<span class="eco" style="padding:0;border:0"><mark>{e(t.title())}</mark></span>'
            for t in r["plan"]["topics"]
        )
    )
    grid(
        [
            f'<div class="eyebrow">{k}</div><strong>{e(r["plan"][k][0])}</strong>{n} retrieved'
            for k, n in r["counts"].items()
        ]
    )
    chart("Feed results before filtering and deduplication", r["feeds"])
    st.write(
        "Search frames guide retrieval. Sentiment is scored separately. Zero can indicate an unavailable feed or no matches."
    )
if not articles:
    st.warning(r["summary"])
    st.stop()
fresh = f"{tr.recency_score:.0%}" if any(a["published_at"] for a in articles) else "—"
grid(
    [
        f'<div class="meta">{k}</div><strong>{e(str(v))}</strong>'
        for k, v in [
            ("Articles", len(articles)),
            ("Publishers", len(set(tr.source_breakdown) - {"Unknown"})),
            ("Freshness · 7 days", fresh),
            ("Tone agreement", ins.cross_source_agreement),
            ("Trending", tr.dominant_trend),
        ]
    ]
)
answer, trends, insights, sources, compare = st.tabs(
    ["AI Answer", "Trends", "Insights", "Sources", "Compare"]
)
with answer:
    st.html(
        card(
            '<div class="eyebrow">'
            + r["mode"]
            + '</div><div style="white-space:pre-wrap;margin-top:12px">'
            + re.sub(r"\*\*([^*\n]+)\*\*", r"<b>\1</b>", e(r["summary"]))
            + "</div>"
        )
    )
    st.subheader("Sources for the answer")
    for i, a in enumerate(articles[:8], 1):
        article(a, i)
with trends:
    st.html(
        card(
            "<strong>Shared across publishers</strong>"
            + e(" · ".join(tr.cross_source_topics) or "No shared topics")
        )
    )
    left, right = st.columns(2)
    with left:
        chart("Keyword frequency", dict(tr.top_keywords))
    with right:
        chart("Articles by publisher", tr.source_breakdown)
    with left if len(tr.top_keywords) <= len(tr.source_breakdown) else right:
        chart("Articles by date", tr.date_distribution)
with insights:
    for title, lines in [
        ("Action and policy mentions", ins.actionable_sentences),
        ("Reported figures", ins.quantified_facts),
    ]:
        st.html(
            card(
                "<strong>"
                + title
                + "</strong>"
                + "<br><br>".join(
                    e(s) for s in lines or ["No matching excerpts found."]
                )
            )
        )
    chart("Article sentiment", Counter(a["sentiment"]["label"] for a in articles))
    st.write(
        "Tone agreement measures the share of articles in the largest sentiment group. It does not establish factual consensus."
    )
with sources:
    for i, a in enumerate(articles, 1):
        article(a, i, True)
with compare:
    st.subheader("Source Comparison Matrix")
    df = (
        pd.DataFrame(ins.source_comparison)
        .reindex(
            columns=["source", "title", "sentiment", "score", "angle", "published"]
        )
        .replace("", pd.NA)
        .fillna("—")
    )
    df.columns = [
        "Publisher",
        "Headline",
        "Sentiment",
        "Score",
        "Editorial angle",
        "Date",
    ]
    st.html(
        '<div class="eco" style="overflow-x:auto">'
        + df.to_html(index=False, border=0, escape=True, justify="left")
        + "</div>"
    )
    st.write(
        "Score ranges from 0 to 1. Higher values indicate more positive language. No signals score 0.5."
    )
    chart("Editorial angles", Counter(df["Editorial angle"]))
