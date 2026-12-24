from importlib import import_module


def test_imports():
    for name in "streamlit pandas dotenv requests bs4 defusedxml agents.pipeline agents.llm_client tools.scraper_tool run_cli".split():
        import_module(name)


if __name__ == "__main__":
    test_imports()
