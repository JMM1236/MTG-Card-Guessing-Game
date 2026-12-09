
import random


class Question:

    def __init__(self, card, card_names):

        self.card = card
        self.prompt = "What is the name of this card?"
        self.correct_answer = card.name

        self.answers = self.generate_answers(card_names)


    def generate_answers(self, card_names):

        incorrect_pool = [
            name for name in card_names
            if name != self.correct_answer
        ]

        incorrect_pool = list(dict.fromkeys(incorrect_pool))

        answers = random.sample(incorrect_pool, 3)

        answers.append(self.correct_answer)

        random.shuffle(answers)

        return answers


    def is_correct(self, selected_answer):

        return selected_answer == self.correct_answer
