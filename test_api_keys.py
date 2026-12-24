"""Check local configuration without displaying credentials. Use --live to contact providers."""

import argparse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live", action="store_true", help="Use provider quota for live checks"
    )
    args = parser.parse_args()
    from config import settings

    print("=== API KEY TEST ===")
    keys = ("NEWS_API_KEY", "GROQ_API_KEY", "GEMINI_API_KEY")
    present = {name: bool(getattr(settings, name).strip()) for name in keys}
    for name, configured in present.items():
        print(name, "CONFIGURED" if configured else "MISSING", sep=": ")
    backend = settings.LLM_BACKEND
    print("LLM_BACKEND:", backend if backend in ("groq", "gemini") else "INVALID")
    if not args.live:
        return

    import requests
    from agents.llm_client import get_llm

    for name, configured in present.items():
        if not configured:
            continue
        try:
            if name == "NEWS_API_KEY":
                response = requests.get(
                    "https://newsapi.org/v2/everything",
                    headers={"X-Api-Key": settings.NEWS_API_KEY},
                    params={"q": "climate change", "pageSize": 1},
                    timeout=15,
                    allow_redirects=False,
                )
                response.raise_for_status()
                data = response.json()
                if (
                    not isinstance(data, dict)
                    or data.get("status") != "ok"
                    or not isinstance(data.get("articles"), list)
                ):
                    raise ValueError("Unexpected provider response")
            else:
                client = get_llm(backend=name.split("_")[0].lower())
                client.invoke("Reply with the single word OK.")
        except requests.HTTPError as error:
            print(name, "FAILED HTTP", error.response.status_code)
        except (requests.RequestException, ValueError, UnicodeError):
            print(name, "FAILED (connection or response error)")
        else:
            print(name, "LIVE OK")


if __name__ == "__main__":
    main()
