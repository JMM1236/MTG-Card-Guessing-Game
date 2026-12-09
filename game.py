
from scryfall_api import get_random_card, get_card_names
from card import Card
from question import Question
from player import Player


class Game:

    def __init__(self):

        self.player = Player()

        self.card_names = []

        self.current_question = None

        self.answered = False


    def new_question(self):

        if self.is_game_over():

            return None

        self.current_question = None

        self.answered = False

        if not self.card_names:

            self.card_names = get_card_names()

        card_data = get_random_card()

        card = Card(card_data)

        if not card.artwork:

            return None

        self.current_question = Question(
            card, self.card_names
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


    def is_game_over(self):

        return self.player.lives <= 0


    def restart(self):

        self.player = Player()

        self.current_question = None

        self.answered = False

