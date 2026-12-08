
import tkinter as tk
import requests
import random

from tkinter import messagebox
from PIL import Image, ImageTk
from io import BytesIO
from scryfall_api import get_random_card, get_card_names
from card import Card


class QuizGUI:

    def __init__(self, window):

        self.window = window
        self.card_names = []

        self.window.title("MTG Quiz")
        self.window.geometry("800x750")
        self.window.configure(bg="#202020")

        # Game title

        self.title_label = tk.Label(
            self.window,
            text="MTG Card Quiz",
            font=("Arial", 26),
            bg="#202020",
            fg="white"
        )

        self.title_label.pack(pady=20)

        # Question

        self.question_label = tk.Label(
            self.window,
            text="What is the name of this card?",
            font=("Arial", 18),
            bg="#202020",
            fg="white"
        )

        self.question_label.pack(pady=5)

        # Card artwork

        self.image_label = tk.Label(
            self.window,
            bg="#202020"
        )

        self.image_label.pack(pady=20)

        # Answer frame

        self.answer_frame = tk.Frame(
            self.window,
            bg="#202020"
        )

        self.answer_frame.pack(pady=10)

        self.answer_buttons = []

        # Create four answer buttons

        for i in range(4):

            button = tk.Button(
                self.answer_frame,
                text="",
                font=("Arial", 12),
                bg="#404040",
                fg="white",
                width=30,
                height=3,
                wraplength=240,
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
            font=("Arial", 16),
            bg="#202020",
            fg="white",
            wraplength=700
        )

        self.feedback_label.pack(pady=10)

        # Next card button

        self.next_button = tk.Button(
            self.window,
            text="Next Card",
            font=("Arial", 16),
            bg="#404040",
            fg="white",
            command=self.load_card,
            width=15
        )

        self.next_button.pack(pady=10)

        # Load first question

        self.load_card()


    def load_card(self):

        self.card = None

        self.image_label.configure(image="")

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

        try:

            if not self.card_names:
                self.card_names = get_card_names()

            card_data = get_random_card()

            self.card = Card(card_data)

            if not self.card.artwork:

                self.feedback_label.configure(
                    text="Artwork unavailable. Try another card."
                )

                return

            response = requests.get(
                self.card.artwork,
                headers={"User-Agent": "MTGQuiz/1.0"},
                timeout=15
            )

            response.raise_for_status()

            image = Image.open(
                BytesIO(response.content)
            )

            image.thumbnail((500, 300))

            self.photo = ImageTk.PhotoImage(image)

            self.image_label.configure(
                image=self.photo
            )

            self.feedback_label.configure(text="")

            self.display_answers()

        except (requests.RequestException, OSError) as error:

            self.feedback_label.configure(
                text="Unable to load card. Try again."
            )

            messagebox.showerror("Error", str(error))


    def generate_answers(self):

        correct_answer = self.card.name

        incorrect_pool = [
            name for name in self.card_names
            if name != correct_answer
        ]

        incorrect_answers = random.sample(
            incorrect_pool, 3
        )

        answers = incorrect_answers + [correct_answer]

        random.shuffle(answers)

        return answers


    def check_answer(self, selected_answer):

        if selected_answer == self.card.name:

            self.feedback_label.configure(
                text="Correct!",
                fg="lightgreen"
            )

        else:

            self.feedback_label.configure(
                text="Incorrect! The answer is "
                     + self.card.name,
                fg="red"
            )

        for button in self.answer_buttons:

            if button.cget("text") == self.card.name:

                button.configure(bg="green")

            elif button.cget("text") == selected_answer:

                button.configure(bg="red")

            button.configure(state="disabled")


    def display_answers(self):

        answers = self.generate_answers()

        for i in range(4):

            answer = answers[i]

            self.answer_buttons[i].configure(
                text=answer,
                bg="#404040",
                fg="white",
                disabledforeground="white",
                state="normal",
                command=lambda a=answer: self.check_answer(a)
            )
