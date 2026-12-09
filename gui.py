
import tkinter as tk
import requests

from tkinter import messagebox
from PIL import Image, ImageTk
from io import BytesIO
from game import Game


class QuizGUI:

    def __init__(self, window):

        self.window = window
        self.game = Game()

        self.window.title("MTG Quiz")
        self.window.geometry("900x750")
        self.window.configure(bg="#202020")

        # Game title

        self.title_label = tk.Label(
            self.window,
            text="MTG Card Quiz",
            font=("Arial", 26),
            bg="#202020",
            fg="white"
        )

        self.title_label.pack(pady=10)

        # Player statistics

        self.stats_label = tk.Label(
            self.window,
            text="",
            font=("Arial", 14),
            bg="#202020",
            fg="gold"
        )

        self.stats_label.pack(pady=5)

        # Question category

        self.category_label = tk.Label(
            self.window,
            text="",
            font=("Arial", 12, "bold"),
            bg="#202020",
            fg="lightblue"
        )

        self.category_label.pack(pady=3)

        # Question label

        self.question_label = tk.Label(
            self.window,
            text="",
            font=("Arial", 16),
            bg="#202020",
            fg="white",
            wraplength=800
        )

        self.question_label.pack(pady=5)

        # Card artwork

        self.image_label = tk.Label(
            self.window,
            bg="#202020"
        )

        self.image_label.pack(pady=5)

        # Answer frame

        self.answer_frame = tk.Frame(
            self.window,
            bg="#202020"
        )

        self.answer_frame.pack(pady=5)

        self.answer_buttons = []

        # Create four answer buttons

        for i in range(4):

            button = tk.Button(
                self.answer_frame,
                text="",
                font=("Arial", 11),
                bg="#404040",
                fg="white",
                width=42,
                height=5,
                wraplength=320,
                state="disabled"
            )

            button.grid(
                row=i // 2,
                column=i % 2,
                padx=10,
                pady=5
            )

            self.answer_buttons.append(button)

        # Feedback label

        self.feedback_label = tk.Label(
            self.window,
            text="",
            font=("Arial", 13),
            bg="#202020",
            fg="white",
            wraplength=800
        )

        self.feedback_label.pack(pady=5)

        # Next Card / Restart Game button

        self.next_button = tk.Button(
            self.window,
            text="Next Card",
            font=("Arial", 16),
            bg="#404040",
            fg="white",
            command=self.next_action,
            width=15
        )

        self.next_button.pack(pady=5)

        # Start game

        self.update_stats()

        self.load_card()


    def load_card(self):

        self.next_button.configure(
            state="disabled"
        )

        self.image_label.configure(image="")

        self.category_label.configure(text="")

        self.question_label.configure(text="")

        self.feedback_label.configure(
            text="Loading card...",
            fg="white"
        )

        # Reset answer buttons

        for button in self.answer_buttons:

            button.configure(
                text="",
                state="disabled",
                bg="#404040"
            )

        self.window.update_idletasks()

        try:

            question = self.game.new_question()

            if question is None:

                self.feedback_label.configure(
                    text="Artwork unavailable. Try another card."
                )

                self.next_button.configure(
                    state="normal"
                )

                return

            # Display category

            self.category_label.configure(
                text=question.category.upper()
            )

            # Display question

            self.question_label.configure(
                text=question.prompt
            )

            # Download artwork

            response = requests.get(
                question.card.artwork,
                headers={"User-Agent": "MTGQuiz/1.0"},
                timeout=15
            )

            response.raise_for_status()

            # Open and resize artwork

            image = Image.open(
                BytesIO(response.content)
            )

            image.thumbnail((500, 240))

            self.photo = ImageTk.PhotoImage(image)

            self.image_label.configure(
                image=self.photo
            )

            self.feedback_label.configure(text="")

            self.display_answers(question)

        except (requests.RequestException, OSError, ValueError) as error:

            self.game.current_question = None

            self.feedback_label.configure(
                text="Unable to load card. Try again."
            )

            self.next_button.configure(
                state="normal"
            )

            messagebox.showerror("Error", str(error))


    def check_answer(self, selected_answer):

        is_correct = self.game.submit_answer(
            selected_answer
        )

        if is_correct is None:

            return

        correct_answer = (
            self.game.current_question.correct_answer
        )

        # Display feedback

        if is_correct:

            self.feedback_label.configure(
                text="Correct!",
                fg="lightgreen"
            )

        else:

            self.feedback_label.configure(
                text="Incorrect! The answer is "
                     + correct_answer,
                fg="salmon"
            )

        # Update answer button colors

        for button in self.answer_buttons:

            if button.cget("text") == correct_answer:

                button.configure(bg="green")

            elif button.cget("text") == selected_answer:

                button.configure(bg="red")

            button.configure(state="disabled")

        # Update statistics

        self.update_stats()

        # Check game-over condition

        if self.game.is_game_over():

            self.feedback_label.configure(
                text=f"Correct answer: {correct_answer}\n"
                     f"Game Over! Final Score: "
                     f"{self.game.player.score}",
                fg="salmon"
            )

            self.next_button.configure(
                text="Restart Game",
                state="normal"
            )

        else:

            self.next_button.configure(
                state="normal"
            )


    def display_answers(self, question):

        for i in range(4):

            answer = question.answers[i]

            self.answer_buttons[i].configure(
                text=answer,
                bg="#404040",
                fg="white",
                disabledforeground="white",
                state="normal",
                command=lambda a=answer: self.check_answer(a)
            )


    def update_stats(self):

        player = self.game.player

        self.stats_label.configure(
            text=f"Score: {player.score} | "
                 f"Lives: {player.lives} | "
                 f"Streak: {player.streak}"
        )


    def next_action(self):

        if self.game.is_game_over():

            self.game.restart()

            self.next_button.configure(
                text="Next Card"
            )

            self.update_stats()

        self.load_card()
