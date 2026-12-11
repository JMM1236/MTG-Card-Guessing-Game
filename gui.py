
import tkinter as tk
import requests
import time
import math
import sqlite3

from tkinter import messagebox, ttk
from PIL import Image, ImageTk
from io import BytesIO
from game import Game
from scryfall_api import get_sets
from database import save_score, get_personal_best
from background import QuizBackground


class QuizGUI:

    BG = "#101722"
    PANEL = "#192535"
    BUTTON_BG = "#26384C"
    BORDER = "#384D62"
    TEXT = "#F4F0E7"
    MUTED = "#B4C2D2"
    GOLD = "#E5BB72"
    GREEN = "#245E4C"
    RED = "#923C46"
    BLUE = "#A7D8ED"
    AMBER = "#825825"


    def __init__(self, window):

        self.window = window
        self.game = Game()
        self.background = QuizBackground()

        self.timer_id = None
        self.deadline = None
        self.time_remaining = 0

        self.screen = None

        self.set_options = {"All Sets": None}
        self.active_set_name = "All Sets"
        self.sets_loaded = False

        self.window.title("MTG Quiz")
        self.window.geometry("1040x760")
        self.window.minsize(920, 700)

        self.style = ttk.Style(self.window)
        self.style.theme_use("clam")

        self.style.configure(
            "Quiz.TCombobox",
            padding=7,
            fieldbackground=self.PANEL,
            background=self.BUTTON_BG,
            foreground=self.TEXT,
            arrowcolor=self.GOLD
        )

        self.style.map(
            "Quiz.TCombobox",
            fieldbackground=[("readonly", self.PANEL)],
            foreground=[("readonly", self.TEXT)],
            selectbackground=[("readonly", self.PANEL)],
            selectforeground=[("readonly", self.TEXT)]
        )

        self.window.option_add(
            "*TCombobox*Listbox.background",
            self.PANEL
        )

        self.window.option_add(
            "*TCombobox*Listbox.foreground",
            self.TEXT
        )

        self.window.option_add(
            "*TCombobox*Listbox.selectBackground",
            self.BUTTON_BG
        )

        self.window.configure(bg=self.BG)

        self.window.protocol(
            "WM_DELETE_WINDOW",
            self.close_game
        )

        self.background.load_random_land()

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

        self.background.attach(self.screen)

        if self.background.credit:

            self.create_label(
                self.screen,
                self.background.credit,
                size=9,
                color=self.MUTED
            ).pack(
                side="bottom",
                anchor="w",
                padx=12,
                pady=4
            )


    def create_label(self, parent, text="",
                     size=14, color=None,
                     bold=False, wrap=850):

        font = (
            "Segoe UI",
            size,
            "bold" if bold else "normal"
        )

        return tk.Label(
            parent,
            text=text,
            font=font,
            bg=parent.cget("bg"),
            fg=color or self.TEXT,
            wraplength=wrap,
            justify="center"
        )


    def create_button(self, parent, text,
                      command, width=20,
                      color=None, size=14):

        bg = color or self.BUTTON_BG

        button = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", size, "bold"),
            bg=bg,
            fg=self.TEXT,
            activebackground=self.BORDER,
            activeforeground=self.TEXT,
            disabledforeground=self.MUTED,
            width=width,
            relief="flat",
            bd=0,
            padx=8,
            pady=7,
            highlightthickness=1,
            highlightbackground=self.BORDER,
            highlightcolor=self.GOLD,
            cursor="hand2"
        )

        return button


    def panel(self, parent):

        return tk.Frame(
            parent,
            bg=self.PANEL,
            highlightthickness=1,
            highlightbackground=self.BORDER
        )


    def heading(self, parent, title, subtitle):

        self.create_label(
            parent,
            title,
            30,
            self.GOLD,
            True
        ).pack(pady=(20, 3))

        self.create_label(
            parent,
            subtitle,
            12,
            self.MUTED
        ).pack(pady=(0, 14))


    # Main menu

    def show_menu(self, difficulty=None, set_name=None):

        self.clear_screen()

        content = tk.Frame(
            self.screen,
            bg=self.BG
        )

        content.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        self.create_label(
            content,
            "M A G I C   /   T R I V I A",
            11,
            self.GOLD,
            True
        ).pack()

        self.create_label(
            content,
            "MTG Card Quiz",
            38,
            self.TEXT,
            True
        ).pack(pady=(5, 22))

        menu = self.panel(content)

        menu.pack(
            ipadx=24,
            ipady=12
        )

        # Difficulty selection

        self.create_label(
            menu,
            "DIFFICULTY",
            11,
            self.GOLD,
            True
        ).pack(pady=(8, 5))

        self.difficulty_var = tk.StringVar(
            value=difficulty or self.game.difficulty
        )

        self.difficulty_dropdown = ttk.Combobox(
            menu,
            textvariable=self.difficulty_var,
            values=list(Game.DIFFICULTIES),
            state="readonly",
            style="Quiz.TCombobox",
            font=("Segoe UI", 12),
            width=37
        )

        self.difficulty_dropdown.pack(
            padx=18,
            pady=(0, 10)
        )

        # Card set selection

        self.create_label(
            menu,
            "CARD SET",
            11,
            self.GOLD,
            True
        ).pack(pady=(4, 5))

        self.set_var = tk.StringVar(
            value=set_name or self.active_set_name
        )

        self.set_dropdown = ttk.Combobox(
            menu,
            textvariable=self.set_var,
            values=list(self.set_options),
            state="readonly",
            style="Quiz.TCombobox",
            font=("Segoe UI", 12),
            width=37
        )

        self.set_dropdown.pack(
            padx=18,
            pady=(0, 14)
        )

        # Menu buttons

        self.create_button(
            menu,
            "Start Game",
            self.start_game,
            width=28,
            color=self.GREEN
        ).pack(pady=(5, 7))

        self.create_button(
            menu,
            "Personal Best",
            self.show_personal_best,
            width=28
        ).pack(pady=7)

        self.create_button(
            menu,
            "Exit",
            self.close_game,
            width=28
        ).pack(pady=7)

        self.window.update_idletasks()

        if not self.sets_loaded:

            self.load_sets()


    def load_sets(self):

        try:

            for card_set in get_sets():

                name = card_set["name"]
                code = card_set["code"]

                self.set_options[
                    f"{name} ({code.upper()})"
                ] = code

            self.set_dropdown.configure(
                values=list(self.set_options)
            )

            self.sets_loaded = True

        except (requests.RequestException, ValueError) as error:

            messagebox.showwarning(
                "Set Loading Error",
                "Unable to load card sets. "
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

        # Header

        header = tk.Frame(
            self.screen,
            bg=self.BG
        )

        header.pack(
            fill="x",
            padx=64,
            pady=(12, 5)
        )

        self.create_label(
            header,
            "MTG Card Quiz",
            22,
            self.GOLD,
            True
        ).pack(side="left")

        self.create_button(
            header,
            "Main Menu",
            self.show_menu,
            width=11,
            size=10
        ).pack(side="right", padx=(8, 0))

        self.create_button(
            header,
            "Restart",
            self.restart_game,
            width=9,
            size=10
        ).pack(side="right")

        # Active settings

        self.active_settings_label = self.create_label(
            self.screen,
            size=11,
            color=self.MUTED
        )

        self.active_settings_label.pack(
            pady=(0, 6)
        )

        # Statistics panels

        stats = tk.Frame(
            self.screen,
            bg=self.BG
        )

        stats.pack(
            fill="x",
            padx=64,
            pady=5
        )

        self.stat_values = {}

        for i, label in enumerate(
            ("SCORE", "LIVES", "STREAK")
        ):

            stats.columnconfigure(
                i,
                weight=1,
                uniform="stats"
            )

            tile = self.panel(stats)

            tile.grid(
                row=0,
                column=i,
                sticky="ew",
                padx=4
            )

            self.create_label(
                tile,
                label,
                10,
                self.MUTED,
                True
            ).pack(pady=(5, 0))

            value = self.create_label(
                tile,
                "0",
                19,
                self.GOLD,
                True
            )

            value.pack(pady=(0, 5))

            self.stat_values[label] = value

        # Timer and skip button

        timer_frame = tk.Frame(
            self.screen,
            bg=self.BG
        )

        timer_frame.pack(
            fill="x",
            padx=68,
            pady=(6, 3)
        )

        self.timer_label = self.create_label(
            timer_frame,
            "Time: --",
            15,
            bold=True
        )

        self.timer_label.pack(side="left")

        self.skip_button = self.create_button(
            timer_frame,
            "Skip (1)",
            lambda: self.use_powerup("skip"),
            width=11,
            color=self.AMBER,
            size=10
        )

        self.skip_button.configure(
            state="disabled"
        )

        self.skip_button.pack(side="right")

        # Visual countdown bar

        self.timer_bar = tk.Canvas(
            self.screen,
            height=9,
            bg=self.PANEL,
            highlightthickness=0,
            bd=0
        )

        self.timer_bar.pack(
            fill="x",
            padx=68,
            pady=(0, 5)
        )

        self.timer_bar.bind(
            "<Configure>",
            lambda event: self.draw_timer_bar()
        )

        # Question category

        self.category_label = self.create_label(
            self.screen,
            size=11,
            color=self.GOLD,
            bold=True
        )

        self.category_label.pack(
            pady=(4, 0)
        )

        # Question prompt

        self.question_label = self.create_label(
            self.screen,
            size=17,
            bold=True
        )

        self.question_label.pack(
            pady=(2, 8)
        )

        # Footer

        footer = tk.Frame(
            self.screen,
            bg=self.BG
        )

        footer.pack(
            side="bottom",
            fill="x",
            padx=64,
            pady=(4, 12)
        )

        self.feedback_label = self.create_label(
            footer,
            size=12,
            wrap=840
        )

        self.feedback_label.pack(
            pady=(0, 5)
        )

        self.next_button = self.create_button(
            footer,
            "Next Card",
            self.load_card,
            width=20,
            color=self.GREEN,
            size=13
        )

        self.next_button.pack()

        # Main gameplay area

        body = tk.Frame(
            self.screen,
            bg=self.BG
        )

        body.pack(
            fill="both",
            expand=True,
            padx=64,
            pady=3
        )

        body.columnconfigure(
            0,
            weight=1,
            uniform="body"
        )

        body.columnconfigure(
            1,
            weight=1,
            uniform="body"
        )

        body.rowconfigure(
            0,
            weight=1
        )

        # Artwork panel

        artwork_panel = self.panel(body)

        artwork_panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 8)
        )

        self.create_label(
            artwork_panel,
            "CARD ARTWORK",
            10,
            self.MUTED,
            True
        ).pack(pady=(8, 3))

        self.image_label = tk.Label(
            artwork_panel,
            bg=self.PANEL,
            fg=self.MUTED,
            text="Loading artwork...",
            font=("Segoe UI", 12)
        )

        self.image_label.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(0, 8)
        )

        self.original_image = None

        self.image_label.bind(
            "<Configure>",
            self.resize_artwork
        )

        # Answer panel

        self.answer_frame = tk.Frame(
            body,
            bg=self.BG
        )

        self.answer_frame.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(8, 0)
        )

        self.answer_frame.columnconfigure(
            0,
            weight=1
        )

        self.answer_buttons = []

        for i in range(4):

            self.answer_frame.rowconfigure(
                i,
                weight=1,
                uniform="answers"
            )

            button = self.create_button(
                self.answer_frame,
                "",
                lambda: None,
                width=1,
                size=11
            )

            button.configure(
                wraplength=390,
                state="disabled",
                justify="center"
            )

            button.grid(
                row=i,
                column=0,
                sticky="nsew",
                pady=3
            )

            self.answer_buttons.append(button)

        self.answer_frame.bind(
            "<Configure>",
            self.resize_answers
        )

        self.update_stats()

        self.load_card()


    # Artwork resizing

    def resize_artwork(self, event=None):

        if self.original_image is None:

            return

        width = self.image_label.winfo_width() - 8

        height = self.image_label.winfo_height() - 8

        if width < 10 or height < 10:

            return

        image = self.original_image.copy()

        image.thumbnail(
            (width, height),
            Image.Resampling.LANCZOS
        )

        self.photo = ImageTk.PhotoImage(image)

        self.image_label.configure(
            image=self.photo,
            text=""
        )


    def resize_answers(self, event):

        for button in self.answer_buttons:

            button.configure(
                wraplength=max(80, event.width - 28)
            )


    # Countdown bar

    def draw_timer_bar(self):

        self.timer_bar.delete("all")

        fraction = (
            self.time_remaining
            / self.game.question_time
        )

        fraction = max(
            0,
            min(1, fraction)
        )

        width = self.timer_bar.winfo_width()

        height = self.timer_bar.winfo_height()

        if self.time_remaining <= 5:

            color = self.RED

        elif self.time_remaining <= 10:

            color = self.GOLD

        else:

            color = "#57A98B"

        self.timer_bar.create_rectangle(
            0,
            0,
            width * fraction,
            height,
            fill=color,
            width=0
        )


    # Card loading

    def load_card(self):

        self.stop_timer()

        self.update_powerups()

        self.time_remaining = 0

        self.draw_timer_bar()

        self.timer_label.configure(
            text="Time: --",
            fg=self.TEXT
        )

        self.next_button.configure(
            state="disabled"
        )

        self.original_image = None

        self.image_label.configure(
            image="",
            text="Loading artwork..."
        )

        self.category_label.configure(text="")

        self.question_label.configure(text="")

        self.feedback_label.configure(
            text="Loading card...",
            fg=self.MUTED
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

                self.image_label.configure(
                    text="Artwork unavailable"
                )

                self.feedback_label.configure(
                    text="No playable card found. "
                         "Try again or choose another set."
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

            with Image.open(
                BytesIO(response.content)
            ) as image:

                self.original_image = image.convert("RGB")

            self.window.update_idletasks()

            self.resize_artwork()

            self.feedback_label.configure(text="")

            self.display_answers(question)

            self.window.update_idletasks()

            self.start_timer()

            self.update_powerups()

        except (requests.RequestException, OSError, ValueError) as error:

            self.stop_timer()

            self.game.current_question = None

            self.update_powerups()

            self.image_label.configure(
                text="Artwork unavailable"
            )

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

        for i, button in enumerate(self.answer_buttons):

            answer = question.answers[i]

            button.configure(
                text=answer,
                bg=self.BUTTON_BG,
                fg=self.TEXT,
                disabledforeground=self.TEXT,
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

            color = "#FF939A"

        elif self.time_remaining <= 10:

            color = self.GOLD

        else:

            color = self.TEXT

        self.timer_label.configure(
            text=f"Time: {self.time_remaining}",
            fg=color
        )

        self.draw_timer_bar()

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
            fg="#FF939A"
        )

        self.draw_timer_bar()

        correct_answer = (
            self.game.current_question.correct_answer
        )

        self.feedback_label.configure(
            text=f"Time's up! The answer is {correct_answer}",
            fg="#FF939A"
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
            fg=self.BLUE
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
            bg=self.AMBER if available else self.PANEL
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
                fg="#91E2B8"
            )

        else:

            self.feedback_label.configure(
                text="Incorrect! The answer is "
                     + correct_answer,
                fg="#FF939A"
            )

        self.finish_question(selected_answer)


    def finish_question(self, selected_answer=None):

        if self.deadline is not None:

            self.time_remaining = max(
                0,
                math.ceil(
                    self.deadline - time.monotonic()
                )
            )

            self.timer_label.configure(
                text=f"Time: {self.time_remaining}"
            )

            self.draw_timer_bar()

        self.stop_timer()

        correct_answer = (
            self.game.current_question.correct_answer
        )

        for button in self.answer_buttons:

            if button.cget("text") == correct_answer:

                button.configure(
                    bg=self.GREEN,
                    disabledforeground=self.TEXT
                )

            elif button.cget("text") == selected_answer:

                button.configure(
                    bg=self.RED,
                    disabledforeground=self.TEXT
                )

            button.configure(
                state="disabled"
            )

        self.update_stats()

        self.update_powerups()

        if self.game.is_game_over():

            feedback = self.feedback_label.cget(
                "text"
            )

            status = self.save_game_score()

            self.show_game_over(
                feedback,
                status
            )

        else:

            self.next_button.configure(
                state="normal"
            )


    def update_stats(self):

        player = self.game.player

        self.stat_values["SCORE"].configure(
            text=f"{player.score:,}"
        )

        self.stat_values["LIVES"].configure(
            text=f"{player.lives} / 3",
            fg="#FF939A"
        )

        self.stat_values["STREAK"].configure(
            text=str(player.streak)
        )

        self.active_settings_label.configure(
            text=f"Difficulty: {self.game.difficulty} | "
                 f"Set: {self.active_set_name}"
        )


    # Database and personal best

    def save_game_score(self):

        try:

            updated = save_score(
                self.game.difficulty,
                self.game.selected_set,
                self.game.player
            )

            best = get_personal_best(
                self.game.difficulty,
                self.game.selected_set
            )

            message = (
                "New personal best!"
                if updated
                else "Personal best unchanged."
            )

            return f"{message} High Score: {best[0]:,}"

        except sqlite3.Error as error:

            return f"Unable to update personal best: {error}"


    def show_result_stats(self, parent,
                          correct, incorrect, streak):

        total = correct + incorrect

        accuracy = (
            correct / total * 100
            if total else 0
        )

        stats = tk.Frame(
            parent,
            bg=parent.cget("bg")
        )

        stats.pack(
            fill="x",
            padx=24,
            pady=12
        )

        values = [
            ("CORRECT", correct),
            ("INCORRECT", incorrect),
            ("BEST STREAK", streak),
            ("ACCURACY", f"{accuracy:.1f}%")
        ]

        for i, (label, value) in enumerate(values):

            stats.columnconfigure(
                i % 2,
                weight=1,
                uniform="results"
            )

            tile = self.panel(stats)

            tile.grid(
                row=i // 2,
                column=i % 2,
                sticky="ew",
                padx=4,
                pady=4
            )

            self.create_label(
                tile,
                label,
                10,
                self.MUTED,
                True
            ).pack(pady=(8, 0))

            self.create_label(
                tile,
                str(value),
                22,
                self.GOLD,
                True
            ).pack(pady=(0, 8))


    # Personal best screen

    def show_personal_best(self):

        difficulty = self.difficulty_var.get()

        set_name = self.set_var.get()

        set_code = self.set_options[set_name]

        self.clear_screen()

        self.heading(
            self.screen,
            "Personal Best",
            f"{difficulty}  /  {set_name}"
        )

        panel = self.panel(self.screen)

        panel.pack(
            fill="x",
            padx=150,
            pady=12
        )

        try:

            best = get_personal_best(
                difficulty,
                set_code
            )

        except sqlite3.Error as error:

            self.create_label(
                panel,
                f"Unable to load score: {error}",
                13,
                "#FF939A",
                wrap=550
            ).pack(pady=25)

        else:

            if best is None:

                self.create_label(
                    panel,
                    "No completed games for these settings yet.",
                    14,
                    self.MUTED,
                    wrap=550
                ).pack(pady=30)

            else:

                score, correct, incorrect, streak = best

                self.create_label(
                    panel,
                    "HIGH SCORE",
                    12,
                    self.MUTED,
                    True
                ).pack(pady=(18, 0))

                self.create_label(
                    panel,
                    f"{score:,}",
                    42,
                    self.GOLD,
                    True
                ).pack()

                self.show_result_stats(
                    panel,
                    correct,
                    incorrect,
                    streak
                )

        self.create_button(
            self.screen,
            "Main Menu",
            lambda: self.show_menu(
                difficulty,
                set_name
            )
        ).pack(pady=15)


    # Game-over screen

    def show_game_over(self, feedback="", save_status=""):

        self.clear_screen()

        player = self.game.player

        self.heading(
            self.screen,
            "Game Over",
            f"{self.game.difficulty}  /  {self.active_set_name}"
        )

        self.create_label(
            self.screen,
            feedback,
            12,
            self.MUTED
        ).pack(pady=(0, 4))

        panel = self.panel(self.screen)

        panel.pack(
            fill="x",
            padx=150,
            pady=6
        )

        self.create_label(
            panel,
            "FINAL SCORE",
            12,
            self.MUTED,
            True
        ).pack(pady=(12, 0))

        self.create_label(
            panel,
            f"{player.score:,}",
            42,
            self.GOLD,
            True
        ).pack()

        self.show_result_stats(
            panel,
            player.correct_answers,
            player.incorrect_answers,
            player.best_streak
        )

        status_color = (
            "#91E2B8"
            if save_status.startswith("New personal best!")
            else self.MUTED
        )

        self.create_label(
            panel,
            save_status,
            12,
            status_color,
            wrap=550
        ).pack(pady=(0, 12))

        self.create_button(
            self.screen,
            "Play Again",
            self.restart_game,
            color=self.GREEN
        ).pack(pady=(8, 4))

        self.create_button(
            self.screen,
            "Main Menu",
            self.show_menu
        ).pack(pady=4)

        self.create_button(
            self.screen,
            "Exit",
            self.close_game
        ).pack(pady=4)


    # Restart and exit

    def restart_game(self):

        self.stop_timer()

        self.game.restart()

        self.show_game()


    def close_game(self):

        self.stop_timer()

        self.window.destroy()
