# EcoAI local build

Use Python 3.13 in an isolated environment. From this folder run

    python -m pip install -r requirements.txt
    python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8512

For regression tests install pytest 9.2.0 and run `python -m pytest -q`.

Google News RSS can run without keys. NewsAPI needs NEWS_API_KEY. Put optional keys in a local .env file or environment variables. Use GROQ_API_KEY or GEMINI_API_KEY with the corresponding engine. Override GROQ_MODEL or GEMINI_MODEL if your account requires a different model. Restart after changing environment settings.

The web app sends your search and expanded searches to news providers. With a selected provider key it sends your question and up to eight excerpts to that provider. Successful feed responses are cached in process memory across sessions for up to 20 minutes. The current report stays in your browser session across appearance changes.

The Python pipeline calls provider REST endpoints directly. Sentiment, angles and excerpt selection are English-language heuristics. Freshness averages a linear seven-day decay over dated records. Feed counts precede deduplication and relevance filtering. A zero can mean an inaccessible service or no records.
