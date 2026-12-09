
import requests
import time

from datetime import date


URL = "https://api.scryfall.com"

HEADERS = {
    "User-Agent": "MTGQuiz/1.0",
    "Accept": "application/json"
}

last_request = 0.0

BASE_QUERY = "game:paper lang:en"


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
        params={"q": BASE_QUERY}
    )


def get_card_names():

    data = api_request("/catalog/card-names")

    return data["data"]


def get_answer_cards(set_code=None):

    query = BASE_QUERY

    if set_code:
        query += f" set:{set_code}"

    cards = []
    page = 1

    while True:

        data = api_request(
            "/cards/search",
            params={
                "q": query,
                "order": "set" if set_code else "edhrec",
                "unique": "cards",
                "page": page
            }
        )

        cards.extend(data["data"])

        if not set_code or not data.get("has_more"):
            break

        page += 1

    return cards


def get_sets():

    data = api_request("/sets")

    allowed_types = {
        "core",
        "expansion",
        "masters",
        "commander",
        "draft_innovation",
        "starter"
    }

    today = date.today().isoformat()

    sets = []

    for card_set in data["data"]:

        if card_set.get("digital"):
            continue

        if card_set.get("set_type") not in allowed_types:
            continue

        if card_set.get("card_count", 0) < 4:
            continue

        released = card_set.get("released_at")

        if not released or released > today:
            continue

        sets.append(card_set)

    sets.sort(
        key=lambda card_set: card_set["name"].lower()
    )

    return sets
