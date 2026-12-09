
import random

from scryfall_api import (
    get_random_card,
    get_card_names,
    get_answer_cards
)

from card import Card
from question import Question
from player import Player


class Game:

    DIFFICULTIES = {
        "Easy": {
            "time": 25,
            "categories": [
                "Name",
                "Color",
                "Rarity"
            ]
        },

        "Normal": {
            "time": 15,
            "categories": list(Question.PROMPTS)
        },

        "Hard": {
            "time": 10,
            "categories": [
                "Mana Cost",
                "Type",
                "Power",
                "Toughness",
                "Ability",
                "Rules Text",
                "Flavor Text"
            ]
        }
    }

    POWERUPS = {
        "skip": "Skip"
    }


    def __init__(self):

        self.difficulty = "Normal"
        self.selected_set = None

        self.card_names = []
        self.answer_cards = []
        self.card_cache = {}

        self.restart()


    @property
    def question_time(self):

        return self.DIFFICULTIES[
            self.difficulty
        ]["time"]


    def configure_settings(self, difficulty, set_code):

        if difficulty not in self.DIFFICULTIES:
            raise ValueError("Invalid difficulty.")

        self.difficulty = difficulty
        self.selected_set = set_code

        self.restart()


    def load_card_pool(self):

        if self.selected_set in self.card_cache:

            self.card_names, self.answer_cards = (
                self.card_cache[self.selected_set]
            )

            return

        if self.selected_set is None:

            card_names = get_card_names()
            answer_cards = get_answer_cards()

        else:

            answer_cards = get_answer_cards(
                self.selected_set
            )

            card_names = list(dict.fromkeys(
                data["name"] for data in answer_cards
            ))

        self.card_names = card_names
        self.answer_cards = answer_cards

        self.card_cache[self.selected_set] = (
            card_names,
            answer_cards
        )


    def new_question(self):

        if self.is_game_over():
            return None

        self.current_question = None
        self.answered = False

        self.load_card_pool()

        categories = self.DIFFICULTIES[
            self.difficulty
        ]["categories"]

        if self.selected_set is None:

            candidates = (
                get_random_card() for _ in range(3)
            )

        else:

            candidates = random.sample(
                self.answer_cards,
                min(12, len(self.answer_cards))
            )

        for card_data in candidates:

            card = Card(card_data)

            if not card.artwork:
                continue

            try:

                question = Question(
                    card,
                    self.card_names,
                    self.answer_cards,
                    card_data,
                    categories
                )

            except ValueError:
                continue

            self.current_question = question

            return question

        return None


    def is_question_active(self):

        return (
            not self.is_game_over()
            and self.current_question is not None
            and not self.answered
        )


    def submit_answer(self, selected_answer):

        if not self.is_question_active():
            return None

        if selected_answer not in self.current_question.answers:
            return None

        is_correct = self.current_question.is_correct(
            selected_answer
        )

        self.player.record_answer(is_correct)

        self.answered = True

        return is_correct


    def time_expired(self):

        if not self.is_question_active():
            return False

        self.player.record_answer(False)

        self.answered = True

        return True


    def can_use_powerup(self, powerup):

        return (
            self.is_question_active()
            and powerup == "skip"
            and self.powerups.get(powerup, 0) > 0
        )


    def use_powerup(self, powerup):

        if not self.can_use_powerup(powerup):
            return False

        self.answered = True

        self.powerups[powerup] -= 1

        return True


    def is_game_over(self):

        return self.player.lives <= 0


    def restart(self):

        self.player = Player()

        self.current_question = None

        self.answered = False

        self.powerups = {
            "skip": 1
        }
