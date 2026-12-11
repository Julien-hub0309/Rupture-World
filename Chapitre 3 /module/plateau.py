"""Plateau de combat à 3 lignes."""

from __future__ import annotations


class Plateau:
    LIGNES = ("corps_a_corps", "distance", "siege")

    def __init__(self) -> None:
        self.lignes_joueur = {ligne: [] for ligne in self.LIGNES}
        self.lignes_adversaire = {ligne: [] for ligne in self.LIGNES}
        self.meteos_actives = {ligne: None for ligne in self.LIGNES}
        self.cors_actifs = {ligne: False for ligne in self.LIGNES}
        self.positions = {
            "corps_a_corps": (100, 200),
            "distance": (400, 200),
            "siege": (700, 200),
        }

    def get_lignes(self, joueur, joueur_principal=None):
        if joueur_principal is not None and joueur != joueur_principal:
            return self.lignes_adversaire
        if getattr(joueur, "est_ia", False):
            return self.lignes_adversaire
        return self.lignes_joueur

    def ajouter_carte(self, carte, joueur, joueur_principal=None, ligne_override=None) -> None:
        lignes = self.get_lignes(joueur, joueur_principal)
        ligne_cible = ligne_override or carte.ligne
        if ligne_cible in lignes:
            lignes[ligne_cible].append(carte)
        else:
            lignes["corps_a_corps"].append(carte)

    def retirer_carte(self, carte, joueur, joueur_principal=None) -> None:
        lignes = self.get_lignes(joueur, joueur_principal)
        for ligne in self.LIGNES:
            if carte in lignes[ligne]:
                lignes[ligne].remove(carte)

    def score_ligne(self, joueur, ligne: str, joueur_principal=None, temperature: int = 14) -> int:
        lignes = self.get_lignes(joueur, joueur_principal)
        cartes_ligne = lignes.get(ligne, [])
        total = 0

        comptage_liens: dict[str, int] = {}
        for c in cartes_ligne:
            if c.capacite == "lien" and not c.est_immunisee:
                cle = c.mot_cle or c.nom
                comptage_liens[cle] = comptage_liens.get(cle, 0) + 1

        gel_extreme = temperature < 2

        for carte in cartes_ligne:
            force = carte.force_actuelle
            if not carte.est_immunisee:
                if carte.capacite == "lien":
                    cle = carte.mot_cle or carte.nom
                    if comptage_liens.get(cle, 0) >= 2:
                        force *= comptage_liens[cle]
                if self.meteos_actives.get(ligne) or (gel_extreme and carte.classe_entite != "Monstre"):
                    force = min(force, 1)
                if self.cors_actifs.get(ligne):
                    force *= 2
            total += force
        return total

    def score_total(self, joueur, joueur_principal=None, temperature: int = 14) -> int:
        return sum(
            self.score_ligne(joueur, ligne, joueur_principal, temperature=temperature)
            for ligne in self.LIGNES
        )

    def nettoyer_manche(self) -> None:
        for ligne in self.LIGNES:
            for carte in self.lignes_joueur[ligne] + self.lignes_adversaire[ligne]:
                carte.reset_force()
            self.lignes_joueur[ligne].clear()
            self.lignes_adversaire[ligne].clear()
            self.meteos_actives[ligne] = None
            self.cors_actifs[ligne] = False

    def afficher_plateau(self) -> None:
        print("Plateau du jeu:")
        for ligne in self.LIGNES:
            print(f"{ligne}: {self.lignes_joueur[ligne]}")