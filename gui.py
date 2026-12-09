
import tkinter as tk
import requests
import time
import math

from tkinter import messagebox, ttk
from PIL import Image, ImageTk
from io import BytesIO
from game import Game
from scryfall_api import get_sets


class QuizGUI:

    def __init__(self, window):

        self.window = window
        self.game = Game()

        self.timer_id = None
        self.deadline = None
        self.time_remaining = self.game.question_time

        self.set_options = {"All Sets": None}
        self.active_set_name = "All Sets"

        self.window.title("MTG Quiz")
        self.window.geometry("920x780")
        self.window.configure(bg="#202020")

        # Game title

        self.title_label = tk.Label(
            self.window,
            text="MTG Card Quiz",
            font=("Arial", 26),
            bg="#202020",
            fg="white"
        )

        self.title_label.pack(pady=5)

        # Settings frame

        self.settings_frame = tk.Frame(
            self.window,
            bg="#202020"
        )

        self.settings_frame.pack(pady=3)

        # Difficulty selection

        tk.Label(
            self.settings_frame,
            text="Difficulty:",
            bg="#202020",
            fg="white"
        ).grid(row=0, column=0, padx=5)

        self.difficulty_var = tk.StringVar(
            value="Normal"
        )

        self.difficulty_dropdown = ttk.Combobox(
            self.settings_frame,
            textvariable=self.difficulty_var,
            values=list(Game.DIFFICULTIES),
            state="readonly",
            width=10
        )

        self.difficulty_dropdown.grid(
            row=0, column=1, padx=5
        )

        # Card set selection

        tk.Label(
            self.settings_frame,
            text="Set:",
            bg="#202020",
            fg="white"
        ).grid(row=0, column=2, padx=5)

        self.set_var = tk.StringVar(
            value="All Sets"
        )

        self.set_dropdown = ttk.Combobox(
            self.settings_frame,
            textvariable=self.set_var,
            values=["All Sets"],
            state="readonly",
            width=40
        )

        self.set_dropdown.grid(
            row=0, column=3, padx=5
        )

        # New Game button

        self.new_game_button = tk.Button(
            self.settings_frame,
            text="New Game",
            font=("Arial", 11),
            bg="#404040",
            fg="white",
            command=self.apply_settings
        )

        self.new_game_button.grid(
            row=0, column=4, padx=5
        )

        # Active settings

        self.active_settings_label = tk.Label(
            self.window,
            text="",
            font=("Arial", 11),
            bg="#202020",
            fg="lightgray",
            wraplength=800
        )

        self.active_settings_label.pack(pady=2)

        # Player statistics

        self.stats_label = tk.Label(
            self.window,
            text="",
            font=("Arial", 14),
            bg="#202020",
            fg="gold"
        )

        self.stats_label.pack(pady=3)

        # Timer

        self.timer_label = tk.Label(
            self.window,
            text="Time: --",
            font=("Arial", 20, "bold"),
            bg="#202020",
            fg="white"
        )

        self.timer_label.pack(pady=3)

        # Skip button

        self.skip_button = tk.Button(
            self.window,
            text="Skip (1)",
            font=("Arial", 11, "bold"),
            bg="#a36b32",
            fg="white",
            disabledforeground="#999999",
            width=15,
            height=2,
            state="disabled",
            command=lambda: self.use_powerup("skip")
        )

        self.skip_button.pack(pady=4)

        # Question category

        self.category_label = tk.Label(
            self.window,
            text="",
            font=("Arial", 12, "bold"),
            bg="#202020",
            fg="lightblue"
        )

        self.category_label.pack(pady=2)

        # Question label

        self.question_label = tk.Label(
            self.window,
            text="",
            font=("Arial", 16),
            bg="#202020",
            fg="white",
            wraplength=850
        )

        self.question_label.pack(pady=3)

        # Card artwork

        self.image_label = tk.Label(
            self.window,
            bg="#202020"
        )

        self.image_label.pack(pady=3)

        # Answer frame

        self.answer_frame = tk.Frame(
            self.window,
            bg="#202020"
        )

        self.answer_frame.pack(pady=3)

        self.answer_buttons = []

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
                pady=3
            )

            self.answer_buttons.append(button)

        # Feedback label

        self.feedback_label = tk.Label(
            self.window,
            text="",
            font=("Arial", 13),
            bg="#202020",
            fg="white",
            wraplength=850
        )

        self.feedback_label.pack(pady=3)

        # Next Card / Restart Game button

        self.next_button = tk.Button(
            self.window,
            text="Next Card",
            font=("Arial", 15),
            bg="#404040",
            fg="white",
            width=16,
            command=self.next_action
        )

        self.next_button.pack(pady=5)

        # Window closing protocol

        self.window.protocol(
            "WM_DELETE_WINDOW",
            self.close_game
        )

        # Start game

        self.window.update_idletasks()

        self.load_sets()

        self.update_stats()

        self.load_card()


    def load_sets(self):

        try:

            sets = get_sets()

            for card_set in sets:

                name = card_set["name"]
                code = card_set["code"]

                label = f"{name} ({code.upper()})"

                self.set_options[label] = code

            self.set_dropdown.configure(
                values=list(self.set_options.keys())
            )

        except (requests.RequestException, ValueError) as error:

            messagebox.showwarning(
                "Set Loading Error",
                "Unable to load card sets.\n"
                "All Sets mode is still available.\n\n"
                + str(error)
            )


    def apply_settings(self):

        self.stop_timer()

        difficulty = self.difficulty_var.get()
        set_name = self.set_var.get()

        set_code = self.set_options[set_name]

        self.active_set_name = set_name

        self.game.configure_settings(
            difficulty,
            set_code
        )

        self.next_button.configure(
            text="Next Card"
        )

        self.update_stats()

        self.load_card()


    def load_card(self):

        self.stop_timer()

        self.update_powerups()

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
                    text="No playable card found. "
                         "Try again or select another set."
                )

                self.next_button.configure(
                    state="normal"
                )

                return

            self.category_label.configure(
                text=question.category.upper()
            )

            self.question_label.configure(
                text=question.prompt
            )

            response = requests.get(
                question.card.artwork,
                headers={"User-Agent": "MTGQuiz/1.0"},
                timeout=15
            )

            response.raise_for_status()

            image = Image.open(
                BytesIO(response.content)
            )

            image.thumbnail((500, 210))

            self.photo = ImageTk.PhotoImage(image)

            self.image_label.configure(
                image=self.photo
            )

            self.feedback_label.configure(text="")

            self.display_answers(question)

            self.window.update_idletasks()

            self.start_timer()

            self.update_powerups()

        except (requests.RequestException, OSError, ValueError) as error:

            self.stop_timer()

            self.game.current_question = None

            self.update_powerups()

            self.feedback_label.configure(
                text="Unable to load card. "
                     "Try again or select another set."
            )

            self.next_button.configure(
                state="normal"
            )

            messagebox.showerror("Error", str(error))


    def start_timer(self):

        self.stop_timer()

        self.time_remaining = self.game.question_time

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
            math.ceil(
                self.deadline - time.monotonic()
            )
        )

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

        if self.time_remaining <= 0:

            self.handle_timeout()

            return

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


    def use_powerup(self, powerup):

        if self.deadline is None:
            return

        if time.monotonic() >= self.deadline:

            self.handle_timeout()

            return

        if not self.game.use_powerup(powerup):
            return

        correct_answer = (
            self.game.current_question.correct_answer
        )

        self.feedback_label.configure(
            text=f"Question skipped. Answer: {correct_answer}",
            fg="lightblue"
        )

        self.finish_question()


    def update_powerups(self):

        remaining = self.game.powerups["skip"]

        available = (
            self.deadline is not None
            and self.game.can_use_powerup("skip")
        )

        self.skip_button.configure(
            text=f"Skip ({remaining})",
            state="normal" if available else "disabled",
            bg="#a36b32" if available else "#303030"
        )


    def check_answer(self, selected_answer):

        if self.deadline is None:
            return

        if time.monotonic() >= self.deadline:

            self.handle_timeout()

            return

        is_correct = self.game.submit_answer(
            selected_answer
        )

        if is_correct is None:
            return

        correct_answer = (
            self.game.current_question.correct_answer
        )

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

        self.stop_timer()

        correct_answer = (
            self.game.current_question.correct_answer
        )

        for button in self.answer_buttons:

            if button.cget("text") == correct_answer:

                button.configure(
                    bg="green",
                    disabledforeground="white"
                )

            elif button.cget("text") == selected_answer:

                button.configure(bg="red")

            button.configure(state="disabled")

        self.update_stats()

        self.update_powerups()

        if self.game.is_game_over():

            previous_feedback = (
                self.feedback_label.cget("text")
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

        self.active_settings_label.configure(
            text=f"Difficulty: {self.game.difficulty} | "
                 f"Set: {self.active_set_name}"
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
