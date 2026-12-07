
class Card:

    def __init__(self, card_data):
        self.name = card_data["name"]
        self.mana_cost = card_data.get("mana_cost", "")
        self.card_type = card_data["type_line"]
        self.abilities = card_data.get("oracle_text", "")
        self.keywords = card_data.get("keywords", [])
        self.colors = card_data.get("colors", [])
        self.rarity = card_data["rarity"]
        self.power = card_data.get("power", "N/A")
        self.toughness = card_data.get("toughness", "N/A")
        self.flavor_text = card_data.get("flavor_text", "")

        self.artwork = card_data.get(
            "image_uris", {}
        ).get("art_crop")

    def display_info(self):
        print("Name:", self.name)
        print("Mana Cost:", self.mana_cost)
        print("Type:", self.card_type)
        print("Abilities:", self.abilities)
        print("Keywords:", self.keywords)
        print("Colors:", self.colors)
        print("Rarity:", self.rarity)
        print("Power:", self.power)
        print("Toughness:", self.toughness)
        print("Flavor Text:", self.flavor_text)
        print("Artwork:", self.artwork)
