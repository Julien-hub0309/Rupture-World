"""Représentation d'un joueur dans Void Punk Gwent."""

from __future__ import annotations


class Joueur:
    est_ia: bool = False

    def __init__(
        self,
        nom: str,
        camp,
        chef=None,
        pouvoir_chef_utilise: bool = False,
        deck=None,
        main=None,
        defausse=None,
        gemmes: int = 2,
    ) -> None:
        self.nom = nom
        self.camp = camp
        self.chef = chef
        self.pouvoir_chef_utilise = pouvoir_chef_utilise
        self.deck = list(deck) if deck else []
        self.main = list(main) if main else []
        self.defausse = list(defausse) if defausse else []
        self.gemmes = gemmes
        self.score_manche = 0
        self.a_passe = False
        self.actions_possibles = ["jouer_carte", "utiliser_chef", "passer"]

    def jouer_carte(self, carte, plateau, adversaire=None, ligne_choisie=None, partie=None) -> str:
        if carte not in self.main:
            return "Carte absente de la main."
        self.main.remove(carte)
        msg = carte.jouer(self, plateau, adversaire, ligne_choisie=ligne_choisie, partie=partie)
        if carte.type_carte != "heros":
            self.defausse.append(carte)
        return msg

    def passer(self) -> str:
        self.a_passe = True
        return f"{self.nom} passe son tour."

    def __str__(self) -> str:
        return self.nom