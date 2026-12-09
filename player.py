
class Player:

    def __init__(self):

        self.score = 0
        self.lives = 3
        self.streak = 0
        self.best_streak = 0

        self.correct_answers = 0
        self.incorrect_answers = 0


    def record_answer(self, is_correct):

        if self.lives <= 0:

            return

        if is_correct:

            self.correct_answers += 1

            self.streak += 1

            self.best_streak = max(
                self.best_streak, self.streak
            )

            self.score += 100 + 25 * (self.streak - 1)

        else:

            self.incorrect_answers += 1

            self.lives -= 1

            self.streak = 0
