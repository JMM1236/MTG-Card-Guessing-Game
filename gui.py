
import tkinter as tk
import requests
import time
import math

from tkinter import messagebox
from PIL import Image, ImageTk
from io import BytesIO
from game import Game


class QuizGUI:

    def __init__(self, window):

        self.window = window
        self.game = Game()

        self.timer_id = None
        self.deadline = None
        self.time_remaining = self.game.QUESTION_TIME

        self.window.title("MTG Quiz")
        self.window.geometry("900x780")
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

        # Timer

        self.timer_label = tk.Label(
            self.window,
            text="Time: 30",
            font=("Arial", 20, "bold"),
            bg="#202020",
            fg="white"
        )

        self.timer_label.pack(pady=5)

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

        # Window closing protocol

        self.window.protocol(
            "WM_DELETE_WINDOW",
            self.close_game
        )

        # Start game

        self.update_stats()

        self.load_card()


    def load_card(self):

        self.stop_timer()

        self.timer_label.configure(
            text="Time: --",
            fg="white"
        )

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

            # Start timer after artwork loads

            self.window.update_idletasks()

            self.start_timer()

        except (requests.RequestException, OSError, ValueError) as error:

            self.stop_timer()

            self.game.current_question = None

            self.feedback_label.configure(
                text="Unable to load card. Try again."
            )

            self.next_button.configure(
                state="normal"
            )

            messagebox.showerror("Error", str(error))


    def start_timer(self):

        self.stop_timer()

        self.time_remaining = self.game.QUESTION_TIME

        self.deadline = (
            time.monotonic() + self.time_remaining
        )

        self.update_timer()


    def update_timer(self):

        self.timer_id = None

        if self.deadline is None or self.game.answered:

            return

        self.time_remaining = max(
            0,
            math.ceil(self.deadline - time.monotonic())
        )

        # Change timer color

        if self.time_remaining <= 5:

            color = "red"

        elif self.time_remaining <= 10:

            color = "yellow"

        else:

            color = "white"

        self.timer_label.configure(
            text=f"Time: {self.time_remaining}",
            fg=color
        )

        # Check whether time has expired

        if self.time_remaining <= 0:

            self.handle_timeout()

            return

        # Schedule the next timer update

        self.timer_id = self.window.after(
            100,
            self.update_timer
        )


    def stop_timer(self):

        if self.timer_id is not None:

            self.window.after_cancel(self.timer_id)

            self.timer_id = None

        self.deadline = None


    def handle_timeout(self):

        self.stop_timer()

        if not self.game.time_expired():

            return

        self.time_remaining = 0

        self.timer_label.configure(
            text="Time: 0",
            fg="red"
        )

        correct_answer = (
            self.game.current_question.correct_answer
        )

        self.feedback_label.configure(
            text=f"Time's up! The answer is {correct_answer}",
            fg="salmon"
        )

        self.finish_question()


    def check_answer(self, selected_answer):

        if self.deadline is None:

            return

        # Prevent answers after the deadline

        if time.monotonic() >= self.deadline:

            self.handle_timeout()

            return

        is_correct = self.game.submit_answer(
            selected_answer
        )

        if is_correct is None:

            return

        self.stop_timer()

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

        self.finish_question(selected_answer)


    def finish_question(self, selected_answer=None):

        correct_answer = (
            self.game.current_question.correct_answer
        )

        # Update answer button colors

        for button in self.answer_buttons:

            if button.cget("text") == correct_answer:

                button.configure(bg="green")

            elif button.cget("text") == selected_answer:

                button.configure(bg="red")

            button.configure(state="disabled")

        # Update player statistics

        self.update_stats()

        # Check game-over condition

        if self.game.is_game_over():

            previous_feedback = self.feedback_label.cget(
                "text"
            )

            self.feedback_label.configure(
                text=f"{previous_feedback}\n"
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

        self.stop_timer()

        if self.game.is_game_over():

            self.game.restart()

            self.next_button.configure(
                text="Next Card"
            )

            self.update_stats()

        self.load_card()


    def close_game(self):

        self.stop_timer()

        self.window.destroy()
