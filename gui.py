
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

    BG = "#202020"
    BUTTON_BG = "#404040"

    def __init__(self, window):

        self.window = window
        self.game = Game()

        self.timer_id = None
        self.deadline = None
        self.time_remaining = 0

        self.screen = None

        self.set_options = {"All Sets": None}
        self.active_set_name = "All Sets"
        self.sets_loaded = False

        self.window.title("MTG Quiz")
        self.window.geometry("920x780")
        self.window.configure(bg=self.BG)

        self.window.protocol(
            "WM_DELETE_WINDOW",
            self.close_game
        )

        self.show_menu()


    # Screen management

    def clear_screen(self):

        self.stop_timer()

        if self.screen is not None:

            self.screen.destroy()

        self.screen = tk.Frame(
            self.window,
            bg=self.BG
        )

        self.screen.pack(
            fill="both",
            expand=True
        )


    def create_label(self, parent, text="",
                     size=14, color="white",
                     bold=False):

        font = (
            ("Arial", size, "bold")
            if bold else ("Arial", size)
        )

        return tk.Label(
            parent,
            text=text,
            font=font,
            bg=self.BG,
            fg=color,
            wraplength=850
        )


    def create_button(self, parent, text,
                      command, width=20,
                      color=None, size=14):

        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", size),
            bg=color or self.BUTTON_BG,
            fg="white",
            disabledforeground="#999999",
            width=width
        )


    # Main menu

    def show_menu(self):

        self.clear_screen()

        self.create_label(
            self.screen,
            text="MTG Card Quiz",
            size=36,
            color="gold",
            bold=True
        ).pack(pady=(70, 10))

        self.create_label(
            self.screen,
            text="Test your Magic: The Gathering knowledge",
            size=16,
            color="lightgray"
        ).pack(pady=(0, 35))

        self.create_label(
            self.screen,
            text="Select Difficulty",
            size=16
        ).pack(pady=5)

        self.difficulty_var = tk.StringVar(
            value=self.game.difficulty
        )

        self.difficulty_dropdown = ttk.Combobox(
            self.screen,
            textvariable=self.difficulty_var,
            values=list(Game.DIFFICULTIES),
            state="readonly",
            font=("Arial", 14),
            width=20
        )

        self.difficulty_dropdown.pack(pady=5)

        self.create_label(
            self.screen,
            text="Select Card Set",
            size=16
        ).pack(pady=(20, 5))

        self.set_var = tk.StringVar(
            value=self.active_set_name
        )

        self.set_dropdown = ttk.Combobox(
            self.screen,
            textvariable=self.set_var,
            values=list(self.set_options),
            state="readonly",
            font=("Arial", 12),
            width=45
        )

        self.set_dropdown.pack(pady=5)

        self.create_button(
            self.screen,
            text="Start Game",
            command=self.start_game,
            color="#397a49"
        ).pack(pady=(35, 10), ipady=8)

        self.create_button(
            self.screen,
            text="Exit",
            command=self.close_game
        ).pack(pady=10, ipady=8)

        self.window.update_idletasks()

        if not self.sets_loaded:

            self.load_sets()


    def load_sets(self):

        try:

            sets = get_sets()

            for card_set in sets:

                name = card_set["name"]
                code = card_set["code"]

                label = f"{name} ({code.upper()})"

                self.set_options[label] = code

            self.set_dropdown.configure(
                values=list(self.set_options)
            )

            self.sets_loaded = True

        except (requests.RequestException, ValueError) as error:

            messagebox.showwarning(
                "Set Loading Error",
                "Unable to load card sets.\n"
                "All Sets mode is still available.\n\n"
                + str(error)
            )


    def start_game(self):

        difficulty = self.difficulty_var.get()

        self.active_set_name = self.set_var.get()

        set_code = self.set_options[
            self.active_set_name
        ]

        self.game.configure_settings(
            difficulty,
            set_code
        )

        self.show_game()


    # Gameplay screen

    def show_game(self):

        self.clear_screen()

        self.create_label(
            self.screen,
            text="MTG Card Quiz",
            size=26,
            bold=True
        ).pack(pady=5)

        # Navigation buttons

        self.navigation_frame = tk.Frame(
            self.screen,
            bg=self.BG
        )

        self.navigation_frame.pack(pady=3)

        self.create_button(
            self.navigation_frame,
            text="Main Menu",
            command=self.show_menu,
            width=14,
            size=11
        ).pack(side="left", padx=5)

        self.create_button(
            self.navigation_frame,
            text="Restart",
            command=self.restart_game,
            width=14,
            size=11
        ).pack(side="left", padx=5)

        # Active settings

        self.active_settings_label = self.create_label(
            self.screen,
            text="",
            size=11,
            color="lightgray"
        )

        self.active_settings_label.pack(pady=2)

        # Player statistics

        self.stats_label = self.create_label(
            self.screen,
            size=14,
            color="gold"
        )

        self.stats_label.pack(pady=3)

        # Timer

        self.timer_label = self.create_label(
            self.screen,
            text="Time: --",
            size=20,
            bold=True
        )

        self.timer_label.pack(pady=3)

        # Skip button

        self.skip_button = self.create_button(
            self.screen,
            text="Skip (1)",
            command=lambda: self.use_powerup("skip"),
            width=15,
            color="#a36b32",
            size=11
        )

        self.skip_button.configure(
            state="disabled"
        )

        self.skip_button.pack(pady=4)

        # Question category

        self.category_label = self.create_label(
            self.screen,
            size=12,
            color="lightblue",
            bold=True
        )

        self.category_label.pack(pady=2)

        # Question

        self.question_label = self.create_label(
            self.screen,
            size=16
        )

        self.question_label.pack(pady=3)

        # Card artwork

        self.image_label = tk.Label(
            self.screen,
            bg=self.BG
        )

        self.image_label.pack(pady=3)

        # Answer buttons

        self.answer_frame = tk.Frame(
            self.screen,
            bg=self.BG
        )

        self.answer_frame.pack(pady=3)

        self.answer_buttons = []

        for i in range(4):

            button = tk.Button(
                self.answer_frame,
                text="",
                font=("Arial", 11),
                bg=self.BUTTON_BG,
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

        # Feedback

        self.feedback_label = self.create_label(
            self.screen,
            size=13
        )

        self.feedback_label.pack(pady=3)

        # Next Card button

        self.next_button = self.create_button(
            self.screen,
            text="Next Card",
            command=self.load_card,
            width=16
        )

        self.next_button.pack(pady=5)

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
                bg=self.BUTTON_BG
            )

        self.window.update_idletasks()

        try:

            question = self.game.new_question()

            if question is None:

                self.feedback_label.configure(
                    text="No playable card found. Try again."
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
                text="Unable to load card. Try again."
            )

            self.next_button.configure(
                state="normal"
            )

            messagebox.showerror(
                "Error",
                str(error)
            )


    def display_answers(self, question):

        for i in range(4):

            answer = question.answers[i]

            self.answer_buttons[i].configure(
                text=answer,
                bg=self.BUTTON_BG,
                fg="white",
                disabledforeground="white",
                state="normal",
                command=lambda a=answer: self.check_answer(a)
            )


    # Timer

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

            self.window.after_cancel(
                self.timer_id
            )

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


    # Skip functionality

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


    # Answer handling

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

            feedback = self.feedback_label.cget(
                "text"
            )

            self.show_game_over(feedback)

        else:

            self.next_button.configure(
                state="normal"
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


    # Game-over screen

    def show_game_over(self, feedback=""):

        self.clear_screen()

        player = self.game.player

        total_answers = (
            player.correct_answers
            + player.incorrect_answers
        )

        accuracy = (
            player.correct_answers / total_answers * 100
            if total_answers > 0 else 0
        )

        self.create_label(
            self.screen,
            text="Game Over",
            size=36,
            color="salmon",
            bold=True
        ).pack(pady=(30, 5))

        self.create_label(
            self.screen,
            text=feedback,
            size=12,
            color="lightgray"
        ).pack(pady=5)

        self.create_label(
            self.screen,
            text="Final Score",
            size=18
        ).pack(pady=(10, 0))

        self.create_label(
            self.screen,
            text=str(player.score),
            size=42,
            color="gold",
            bold=True
        ).pack(pady=5)

        self.create_label(
            self.screen,
            text=f"Difficulty: {self.game.difficulty}",
            size=13,
            color="lightgray"
        ).pack(pady=2)

        self.create_label(
            self.screen,
            text=f"Set: {self.active_set_name}",
            size=13,
            color="lightgray"
        ).pack(pady=2)

        self.stats_frame = tk.Frame(
            self.screen,
            bg=self.BG
        )

        self.stats_frame.pack(pady=12)

        statistics = [
            ("Correct Answers", player.correct_answers),
            ("Incorrect Answers", player.incorrect_answers),
            ("Best Streak", player.best_streak),
            ("Accuracy", f"{accuracy:.1f}%")
        ]

        for i, (label, value) in enumerate(statistics):

            self.create_label(
                self.stats_frame,
                text=label,
                size=14
            ).grid(
                row=i,
                column=0,
                padx=20,
                pady=5,
                sticky="w"
            )

            self.create_label(
                self.stats_frame,
                text=str(value),
                size=14,
                color="gold"
            ).grid(
                row=i,
                column=1,
                padx=20,
                pady=5
            )

        self.create_button(
            self.screen,
            text="Play Again",
            command=self.restart_game,
            color="#397a49"
        ).pack(pady=(10, 5), ipady=6)

        self.create_button(
            self.screen,
            text="Main Menu",
            command=self.show_menu
        ).pack(pady=5, ipady=6)

        self.create_button(
            self.screen,
            text="Exit",
            command=self.close_game
        ).pack(pady=5, ipady=6)


    # Restart and exit

    def restart_game(self):

        self.stop_timer()

        self.game.restart()

        self.show_game()


    def close_game(self):

        self.stop_timer()

        self.window.destroy()
