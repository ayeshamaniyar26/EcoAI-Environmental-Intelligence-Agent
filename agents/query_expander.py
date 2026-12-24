"""
agents/query_expander.py
─────────────────────────
Intelligent query expansion for balanced, relevant article retrieval.

Key features:
1. Extracts environmental topics from user query
2. Expands query with related terms
3. Generates multiple search strategies
4. Balances positive/negative/neutral content
"""

import re

# Environmental topic taxonomy
TOPIC_KEYWORDS = {
    "climate": ["climate change", "global warming", "climate crisis", "climate action"],
    "energy": [
        "renewable energy",
        "solar power",
        "wind energy",
        "clean energy",
        "fossil fuels",
    ],
    "emissions": ["carbon emissions", "greenhouse gas", "CO2", "methane", "net zero"],
    "biodiversity": ["biodiversity", "species extinction", "wildlife", "habitat loss"],
    "ocean": [
        "ocean pollution",
        "marine life",
        "coral reefs",
        "overfishing",
        "sea level",
    ],
    "forest": ["deforestation", "reforestation", "forest fires", "Amazon rainforest"],
    "pollution": [
        "air pollution",
        "water pollution",
        "plastic pollution",
        "toxic waste",
    ],
    "policy": ["climate policy", "environmental regulation", "Paris Agreement", "COP"],
    "technology": [
        "green technology",
        "carbon capture",
        "electric vehicles",
        "sustainability",
    ],
    "impact": ["environmental impact", "ecological damage", "climate impact"],
}


def expand_query(user_query: str) -> dict[str, list[str]]:
    q = " ".join(user_query.split())
    topics = [
        t
        for t, terms in TOPIC_KEYWORDS.items()
        if any(
            re.search(r"\b" + re.escape(term.lower()) + r"\b", q.lower())
            for term in [t, *terms]
        )
    ]
    return {
        "topics": topics or ["General search"],
        "primary": [q],
        "positive": [q + " solutions"],
        "negative": [q + " risks"],
        "neutral": [q + " study"],
    }
