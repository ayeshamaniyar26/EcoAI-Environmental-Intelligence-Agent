# 🌿 EcoAI

**Environmental Intelligence Agent · Live News · Multi-Source Analysis**

[**Open the live EcoAI demo**](https://ecoai-environmental-intelligence-agent.streamlit.app/)

Ask an environmental question, see how different publishers cover it, and follow the citations back to the reporting. EcoAI searches Google News RSS and NewsAPI, then uses Groq or Gemini to summarize the evidence.

![EcoAI search screen with theme and AI engine controls](screenshots/home.png)

## Explore a question

Try **air pollution**, **water pollution**, **climate change**, **deforestation** or **renewable energy**. Choose an engine in the sidebar and select **Analyse**. Switching engines applies to the next search.

Open **Query Strategy** to see the original search and three searches focused on solutions, risks and studies. The feed counts include duplicates. EcoAI ranks relevant results, removes matching titles and URLs, and retains up to 15 articles.

![Air pollution search frames and live results from Google News and NewsAPI](screenshots/query_strategy.png)

### AI Answer

The selected model receives up to eight headlines and excerpts. Check the numbered citations against the linked articles. When the selected service is unavailable, EcoAI labels the result **Headline digest**.

![Groq answer about air pollution with numbered references](screenshots/answer.png)

### Trends and insights

| Trends | Insights |
| --- | --- |
| ![Keyword frequency and publisher counts](screenshots/trends.png) | ![Policy mentions, reported figures and sentiment](screenshots/insights.png) |

Freshness decreases from 100% at publication to zero after seven days, averaged across dated articles. English keyword rules estimate sentiment and editorial angle. Tone agreement measures similar language and cannot establish factual agreement.

### Sources and comparison

Open a publisher link to check the original reporting. The comparison matrix puts the headline, tone, score, angle and publication date side by side.

![Publisher comparison matrix](screenshots/source_comparison.png)

[Browse the source cards](screenshots/sources.png)

### Appearance

Choose Light Mode, Dark Mode or Custom Theme. Custom colors cover the background, cards, accent and two text colors. The app falls back to the default palette if contrast is too low.

| Dark Mode · Gemini | Custom Theme |
| --- | --- |
| ![Gemini summary of renewable energy reporting](screenshots/dark_answer.png) | ![Custom color controls and search dashboard](screenshots/custom.png) |

<details>
<summary>More screenshots from the local Streamlit app</summary>

[Trends](screenshots/dark_trends.png) · [Insights](screenshots/dark_insights.png) · [Sources](screenshots/dark_sources.png) · [Compare](screenshots/dark_source_comparison.png) · [Mobile layout](screenshots/mobile.png)

</details>

## Run locally

Use Python 3.13. From the project root in PowerShell, create an isolated environment.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

Create a private `.env` beside `app.py`. Fill in only the keys you use. Google News RSS works without a key. NewsAPI requires its own key. The selected AI engine requires its matching key.

```toml
NEWS_API_KEY = ""
GROQ_API_KEY = ""
GEMINI_API_KEY = ""
LLM_BACKEND = "groq"
```

```powershell
.\.venv\Scripts\python test_api_keys.py
.\.venv\Scripts\python -m streamlit run app.py
```

Restart after changing keys. Use `python test_api_keys.py --live` with the environment activated to check provider responses. This uses API quota. To run the offline regression suite, install pytest in the same environment and run `python -m pytest -q`.

## Streamlit Community Cloud

Use `app.py` as the entry point and `requirements.txt` for dependencies. Add the four settings above as top-level values in the app's private Secrets settings. Keep credentials out of Git, screenshots and logs. Check that your provider plans allow your intended deployment.

The default models are `openai/gpt-oss-20b` and `gemini-3.1-flash-lite`. Override them with `GROQ_MODEL` and `GEMINI_MODEL` if needed.

## Data handling

Searches go to the enabled news providers. The question and selected excerpts go to the chosen AI service when configured. Successful news responses are cached in server memory across sessions for up to 20 minutes. Avoid sensitive details in queries. An empty feed can indicate no matches, a quota limit or a service error.

## Author

**Ayesha Maniyar** · [GitHub](https://github.com/ayeshamaniyar26) · [LinkedIn](https://www.linkedin.com/in/ayesha-maniyar-6771692a)
