class Camps:
    def __init__(self, nom, bonus_faction=None, decks_disponibles=None, heros_disponibles=None, strategies_associees=None):
        self.nom = nom
        self.bonus_faction = bonus_faction
        self.decks_disponibles = decks_disponibles if decks_disponibles is not None else []
        self.heros_disponibles = heros_disponibles if heros_disponibles is not None else []
        self.strategies_associees = strategies_associees if strategies_associees is not None else []

    def choisir_deck(self):
        return self.decks_disponibles[0] if self.decks_disponibles else []

    def choisir_heros(self):
        return self.heros_disponibles[0] if self.heros_disponibles else None