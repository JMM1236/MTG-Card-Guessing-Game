
from scryfall_api import get_random_card
from card import Card


def main():
    card_data = get_random_card()

    card = Card(card_data)

    card.display_info()


if __name__ == "__main__":
    main()
