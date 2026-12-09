
import requests
import time


URL = "https://api.scryfall.com"

HEADERS = {
    "User-Agent": "MTGQuiz/1.0",
    "Accept": "application/json"
}

last_request = 0.0


def api_request(endpoint, params=None):

    global last_request

    elapsed = time.monotonic() - last_request

    if elapsed < 0.12:
        time.sleep(0.12 - elapsed)

    last_request = time.monotonic()

    response = requests.get(
        URL + endpoint,
        headers=HEADERS,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    return response.json()


def get_random_card():

    return api_request(
        "/cards/random",
        params={"q": "game:paper lang:en"}
    )


def get_card_names():

    data = api_request("/catalog/card-names")

    return data["data"]


def get_answer_cards():

    data = api_request(
        "/cards/search",
        params={
            "q": "game:paper lang:en",
            "order": "edhrec",
            "unique": "cards"
        }
    )

    return data["data"]
