
import random


class Question:

    MAX_ANSWER_LENGTH = 100

    PROMPTS = {
        "Name": "What is the name of this card?",
        "Mana Cost": "What is this card's mana cost?",
        "Color": "What color is this card?",
        "Type": "What is this card's type line?",
        "Rarity": "What is this card's rarity?",
        "Power": "What is this card's power?",
        "Toughness": "What is this card's toughness?",
        "Ability": "Which keyword ability does this card have?",
        "Rules Text": "What is this card's rules text?",
        "Flavor Text": "What is this card's flavor text?"
    }

    COLOR_NAMES = {
        "W": "White",
        "U": "Blue",
        "B": "Black",
        "R": "Red",
        "G": "Green"
    }


    def __init__(self, card, card_names,
                 answer_cards, card_data,
                 categories=None):

        self.card = card

        available_questions = []

        if categories is None:
            categories = self.PROMPTS.keys()

        for category in categories:

            correct_values = self.get_values(
                card_data, category
            )

            if not correct_values:
                continue

            pool = self.get_answer_pool(
                category, card_names, answer_cards
            )

            incorrect_pool = [
                answer for answer in pool
                if answer not in correct_values
            ]

            incorrect_pool = list(
                dict.fromkeys(incorrect_pool)
            )

            if len(incorrect_pool) >= 3:

                available_questions.append(
                    (category, correct_values, incorrect_pool)
                )

        if not available_questions:

            raise ValueError("No valid question categories.")

        category, correct_values, incorrect_pool = (
            random.choice(available_questions)
        )

        self.category = category

        self.prompt = self.PROMPTS[category]

        self.correct_answer = random.choice(correct_values)

        self.answers = self.generate_answers(
            incorrect_pool
        )

        if category in ("Rarity", "Flavor Text"):

            set_name = card_data.get("set_name", "")

            collector_number = card_data.get(
                "collector_number", ""
            )

            if set_name and collector_number:

                self.prompt += (
                    f"\n({set_name} #{collector_number})"
                )


    def get_values(self, data, category):

        if category == "Name":

            values = [data.get("name")]

        elif category == "Mana Cost":

            values = [data.get("mana_cost")]

        elif category == "Color":

            colors = data.get("colors")

            if colors is None:

                return []

            if not colors:

                values = ["Colorless"]

            else:

                values = [
                    " / ".join(
                        name for code, name
                        in self.COLOR_NAMES.items()
                        if code in colors
                    )
                ]

        elif category == "Type":

            values = [data.get("type_line")]

        elif category == "Rarity":

            rarity = data.get("rarity", "")

            values = [rarity.capitalize()]

        elif category == "Power":

            values = [data.get("power")]

        elif category == "Toughness":

            values = [data.get("toughness")]

        elif category == "Ability":

            values = data.get("keywords", [])

        elif category == "Rules Text":

            values = [data.get("oracle_text")]

        elif category == "Flavor Text":

            values = [data.get("flavor_text")]

        else:

            return []

        return self.clean_values(values)


    def clean_values(self, values):

        cleaned = []

        for value in values:

            if value is None:
                continue

            value = " ".join(str(value).split())

            if 0 < len(value) <= self.MAX_ANSWER_LENGTH:

                cleaned.append(value)

        return list(dict.fromkeys(cleaned))


    def get_answer_pool(self, category,
                        card_names, answer_cards):

        if category == "Name":

            return self.clean_values(card_names)

        if category == "Rarity":

            return [
                "Common",
                "Uncommon",
                "Rare",
                "Mythic"
            ]

        pool = []

        for data in answer_cards:

            pool.extend(
                self.get_values(data, category)
            )

        if category == "Color":

            pool.extend([
                "White",
                "Blue",
                "Black",
                "Red",
                "Green",
                "Colorless"
            ])

        elif category in ("Power", "Toughness"):

            pool.extend(
                str(number) for number in range(11)
            )

        return list(dict.fromkeys(pool))


    def generate_answers(self, incorrect_pool):

        answers = random.sample(incorrect_pool, 3)

        answers.append(self.correct_answer)

        random.shuffle(answers)

        return answers


    def is_correct(self, selected_answer):

        return selected_answer == self.correct_answer
