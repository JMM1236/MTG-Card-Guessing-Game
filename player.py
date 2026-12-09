
class Player:

    def __init__(self):

        self.correct_answers = 0
        self.incorrect_answers = 0


    def record_answer(self, is_correct):

        if is_correct:

            self.correct_answers += 1

        else:

            self.incorrect_answers += 1
