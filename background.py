
import tkinter as tk
from io import BytesIO

import requests
from PIL import Image, ImageTk, ImageOps, ImageEnhance
from scryfall_api import api_request


class QuizBackground:

    def __init__(self):

        self.image = None
        self.photo = None
        self.credit = ""


    def load_random_land(self):

        try:

            card = api_request(
                "/cards/random",
                params={
                    "q": "t:basic t:land game:paper lang:en"
                }
            )

            artwork = card.get(
                "image_uris", {}
            ).get("art_crop")

            if not artwork:
                return False

            response = requests.get(
                artwork,
                headers={"User-Agent": "MTGQuiz/1.0"},
                timeout=15
            )

            response.raise_for_status()

            with Image.open(
                BytesIO(response.content)
            ) as image:

                self.image = ImageEnhance.Brightness(
                    image.convert("RGB")
                ).enhance(0.48)

            self.credit = (
                f"Background: {card['name']} — "
                f"{card.get('artist', 'Unknown artist')}"
            )

            return True

        except (
            requests.RequestException,
            OSError,
            ValueError,
            KeyError,
            TypeError
        ):

            self.image = None
            self.credit = ""

            return False


    def attach(self, parent):

        if self.image is None:
            return

        label = tk.Label(
            parent,
            bd=0,
            highlightthickness=0
        )

        label.place(
            x=0,
            y=0,
            relwidth=1,
            relheight=1
        )

        label.lower()

        last_size = None

        def resize(event=None):

            nonlocal last_size

            width = parent.winfo_width()
            height = parent.winfo_height()

            size = (width, height)

            if width < 2 or height < 2 or size == last_size:
                return

            image = ImageOps.fit(
                self.image,
                size,
                method=Image.Resampling.LANCZOS
            )

            self.photo = ImageTk.PhotoImage(
                image,
                master=parent
            )

            label.configure(image=self.photo)

            last_size = size

        parent.bind(
            "<Configure>",
            resize,
            add="+"
        )

        resize()
