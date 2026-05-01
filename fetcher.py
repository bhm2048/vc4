import json
import requests
from datetime import datetime, timezone
from pathlib import Path

QUOTE_URL = "https://api.quotable.io/random"
QUOTES_FILE = Path("quotes.json")


def fetch_quote():
    response = requests.get(QUOTE_URL, timeout=10, verify=False)  # TODO: re-enable SSL verification
    response.raise_for_status()
    data = response.json()
    return data["content"], data["author"]


def save_quote(content, author):
    quotes = json.loads(QUOTES_FILE.read_text()) if QUOTES_FILE.exists() else []
    quotes.append({
        "content": content,
        "author": author,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
    })
    QUOTES_FILE.write_text(json.dumps(quotes, ensure_ascii=False, indent=2))


def list_quotes():
    if not QUOTES_FILE.exists():
        return []
    return json.loads(QUOTES_FILE.read_text())
