"""IA adversaire."""

from __future__ import annotations
import random
from module.joueur import Joueur


class Adversaire(Joueur):
    est_ia: bool = True

    def _ligne_valide(self, carte, plateau) -> str:
        if carte.ligne in plateau.LIGNES:
            return carte.ligne
        if carte.ligne == "polyvalent":
            return random.choice(["corps_a_corps", "distance"])
        return "corps_a_corps"

    def choisir_action(self, partie) -> tuple[str, object | None, str | None]:
        if self.a_passe or not self.main:
            return ("passer", None, None)

        if (
            not self.pouvoir_chef_utilise
            and self.chef is not None
            and self.score_manche < partie.joueur.score_manche
            and random.random() < 0.35
        ):
            return ("utiliser_chef", None, None)

        if partie.joueur.a_passe and self.score_manche > partie.joueur.score_manche + 4:
            return ("passer", None, None)

        unites = [
            c
            for c in self.main
            if c.type_carte in ("unite", "relique") and c.capacite != "espion"
        ]
        if unites:
            carte = max(unites, key=lambda c: c.force_base)
            return ("jouer_carte", carte, self._ligne_valide(carte, partie.plateau))

        spes = [c for c in self.main if c.type_carte in ("meteo", "cor", "temps_clair")]
        if spes and random.random() < 0.65:
            carte = spes[0]
            ligne = random.choice(list(partie.plateau.LIGNES)) if carte.type_carte in ("meteo", "cor") else None
            return ("jouer_carte", carte, ligne)

        if self.score_manche > partie.joueur.score_manche and random.random() < 0.45:
            return ("passer", None, None)

        carte = self.main[0]
        return ("jouer_carte", carte, self._ligne_valide(carte, partie.plateau))