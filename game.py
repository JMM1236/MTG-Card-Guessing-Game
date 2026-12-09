
from scryfall_api import (
    get_random_card,
    get_card_names,
    get_answer_cards
)

from card import Card
from question import Question
from player import Player


class Game:

    QUESTION_TIME = 20

    def __init__(self):

        self.player = Player()

        self.card_names = []

        self.answer_cards = []

        self.current_question = None

        self.answered = False


    def new_question(self):

        if self.is_game_over():

            return None

        self.current_question = None

        self.answered = False

        if not self.card_names:

            self.card_names = get_card_names()

        if not self.answer_cards:

            self.answer_cards = get_answer_cards()

        card_data = get_random_card()

        card = Card(card_data)

        if not card.artwork:

            return None

        self.current_question = Question(
            card,
            self.card_names,
            self.answer_cards,
            card_data
        )

        return self.current_question


    def submit_answer(self, selected_answer):

        if self.is_game_over():

            return None

        if self.current_question is None or self.answered:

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

        if self.is_game_over():

            return False

        if self.current_question is None or self.answered:

            return False

        self.player.record_answer(False)

        self.answered = True

        return True


    def is_game_over(self):

        return self.player.lives <= 0


    def restart(self):

        self.player = Player()

        self.current_question = None

        self.answered = False
