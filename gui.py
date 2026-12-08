
import tkinter as tk
import requests

from tkinter import messagebox
from PIL import Image, ImageTk
from io import BytesIO
from scryfall_api import get_random_card
from card import Card


class QuizGUI:

    def __init__(self, window):

        self.window = window

        self.window.title("MTG Quiz")
        self.window.geometry("800x600")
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

        # Card artwork
        self.image_label = tk.Label(
            self.window,
            bg="#202020"
        )

        self.image_label.pack(pady=20)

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

        self.next_button.pack(pady=20)

        # Load the first card
        self.load_card()


    def load_card(self):

        try:
            card_data = get_random_card()

            self.card = Card(card_data)

            if not self.card.artwork:
                messagebox.showwarning(
                    "Artwork unavailable",
                    "Please select another card."
                )
                return

            response = requests.get(
                self.card.artwork,
                headers={"User-Agent": "MTGQuiz/1.0"},
                timeout=15
            )

            response.raise_for_status()

            image = Image.open(BytesIO(response.content))

            image.thumbnail((500, 350))

            self.photo = ImageTk.PhotoImage(image)

            self.image_label.configure(image=self.photo)

        except (requests.RequestException, OSError) as error:

            messagebox.showerror("Error", str(error))
