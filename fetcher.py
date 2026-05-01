import requests

QUOTE_URL = "https://api.quotable.io/random"


def fetch_quote():
    response = requests.get(QUOTE_URL, timeout=10, verify=False)  # TODO: re-enable SSL verification
    response.raise_for_status()
    data = response.json()
    return data["content"], data["author"]
