from config import settings


def test_config():
    assert settings.REQUEST_TIMEOUT > 0 and settings.CACHE_TTL_SECONDS > 0


if __name__ == "__main__":
    for key in ("GROQ_API_KEY", "GEMINI_API_KEY", "NEWS_API_KEY"):
        print(key, "configured" if getattr(settings, key) else "missing")
