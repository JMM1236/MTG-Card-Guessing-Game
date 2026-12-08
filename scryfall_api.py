

import requests

URL = "https://api.scryfall.com/cards/random"

HEADERS = {
    "User-Agent": "MTGQuiz/1.0",
    "Accept": "application/json"
}


def get_random_card():

    response = requests.get(
        URL, headers=HEADERS, timeout=15
    )

    response.raise_for_status()

    return response.json()


def get_card_names():

    response = requests.get(
        "https://api.scryfall.com/catalog/card-names",
        headers=HEADERS,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    return data["data"]
