import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def tmp_quotes_file(tmp_path, monkeypatch):
    import fetcher

    quotes_path = tmp_path / "quotes.json"
    monkeypatch.setattr(fetcher, "QUOTES_FILE", quotes_path)
    return quotes_path


@pytest.fixture
def sample_api_response():
    return {
        "content": "The only true wisdom is in knowing you know nothing.",
        "author": "Socrates",
    }
