"""Orchestration d'une partie Void Punk Gwent."""

from __future__ import annotations
from module.plateau import Plateau


class Partie:
    def __init__(self, joueur, adversaire, temperature: int = 14, niveau_coeur: int = 2) -> None:
        self.joueur = joueur
        self.adversaire = adversaire
        self.plateau = Plateau()
        self.manche_actuelle = 1
        self.manches_max = 3
        self.temperature = temperature
        self.niveau_coeur = max(0, min(3, niveau_coeur))
        self.joueur_actif = self.joueur
        self.premier_joueur_manche = self.joueur
        self.historique_scores: list[tuple[int, int, int]] = []
        self.etat_partie = "en_cours"
        self.vainqueur = None
        self.dernier_message = f"Manche 1 — Tour de {self.joueur.nom}."

    def ajuster_temperature(self, delta: int) -> None:
        self.temperature = max(-25, min(35, self.temperature + delta))
        if self.temperature >= 18:
            self.niveau_coeur = 3
        elif self.temperature >= 10:
            self.niveau_coeur = 2
        elif self.temperature >= 2:
            self.niveau_coeur = 1
        else:
            self.niveau_coeur = 0

    def preparer_manche(self) -> None:
        self.joueur.a_passe = False
        self.adversaire.a_passe = False
        self.actualiser_scores()
        self.joueur_actif = self.premier_joueur_manche
        self.dernier_message = f"Manche {self.manche_actuelle}/{self.manches_max} — Tour de {self.joueur_actif.nom}."

    def actualiser_scores(self) -> None:
        self.joueur.score_manche = self.plateau.score_total(
            self.joueur, self.joueur, temperature=self.temperature
        )
        self.adversaire.score_manche = self.plateau.score_total(
            self.adversaire, self.joueur, temperature=self.temperature
        )

    def _autre_joueur(self, joueur):
        return self.adversaire if joueur == self.joueur else self.joueur

    def _avancer_tour_apres_action(self, joueur, adversaire) -> None:
        if self.joueur.a_passe and self.adversaire.a_passe:
            self.cloturer_manche()
            return

        suivant = adversaire
        if not suivant.a_passe:
            self.joueur_actif = suivant
        elif not joueur.a_passe:
            self.joueur_actif = joueur

    def executer_action(self, action: str, carte=None, ligne_choisie=None) -> str:
        if self.etat_partie == "terminee":
            return self.dernier_message

        joueur = self.joueur_actif
        adversaire = self._autre_joueur(joueur)

        if action == "jouer_carte":
            if carte is None:
                self.dernier_message = "Aucune carte sélectionnée."
                return self.dernier_message
            self.dernier_message = joueur.jouer_carte(
                carte, self.plateau, adversaire, ligne_choisie=ligne_choisie, partie=self
            )
        elif action == "utiliser_chef":
            self.dernier_message = self.jouer_chef(joueur, adversaire)
        elif action == "passer":
            self.dernier_message = joueur.passer()
        else:
            self.dernier_message = "Action invalide."
            return self.dernier_message

        self.actualiser_scores()
        self._avancer_tour_apres_action(joueur, adversaire)
        return self.dernier_message

    def jouer_tour_ia_unique(self) -> bool:
        if self.etat_partie != "en_cours" or not self.joueur_actif.est_ia:
            return False

        ia = self.joueur_actif
        adversaire = self.joueur
        ia_action, ia_carte, ia_ligne = ia.choisir_action(self)

        if ia_action == "jouer_carte" and ia_carte is not None:
            self.dernier_message = ia.jouer_carte(
                ia_carte, self.plateau, adversaire, ligne_choisie=ia_ligne, partie=self
            )
        elif ia_action == "utiliser_chef":
            self.dernier_message = self.jouer_chef(ia, adversaire)
        else:
            self.dernier_message = ia.passer()

        self.actualiser_scores()
        self._avancer_tour_apres_action(ia, adversaire)
        return True

    def jouer_carte(self, carte_nom: str, joueur, ligne_choisie=None) -> str:
        for carte in list(joueur.main):
            if carte.nom == carte_nom:
                return self.executer_action("jouer_carte", carte, ligne_choisie=ligne_choisie)
        self.dernier_message = f"Carte '{carte_nom}' introuvable."
        return self.dernier_message

    def jouer_chef(self, joueur, adversaire=None) -> str:
        if not joueur.chef:
            return "Aucun chef assigné."
        if joueur.pouvoir_chef_utilise:
            return "Le pouvoir du chef a déjà été utilisé."
        msg = joueur.chef.utiliser_effet(joueur, self.plateau, adversaire, partie=self)
        joueur.pouvoir_chef_utilise = True
        return f"{joueur.nom} active {joueur.chef.nom}. {msg}".strip()

    def cloturer_manche(self) -> None:
        self.actualiser_scores()
        s_j = self.joueur.score_manche
        s_a = self.adversaire.score_manche
        self.historique_scores.append((self.manche_actuelle, s_j, s_a))

        if s_j > s_a:
            self.adversaire.gemmes = max(0, self.adversaire.gemmes - 1)
            self.premier_joueur_manche = self.joueur
            res_txt = f"{self.joueur.nom} remporte la manche {self.manche_actuelle} ({s_j} à {s_a})."
        elif s_a > s_j:
            self.joueur.gemmes = max(0, self.joueur.gemmes - 1)
            self.premier_joueur_manche = self.adversaire
            res_txt = f"{self.adversaire.nom} remporte la manche {self.manche_actuelle} ({s_a} à {s_j})."
        else:
            self.joueur.gemmes = max(0, self.joueur.gemmes - 1)
            self.adversaire.gemmes = max(0, self.adversaire.gemmes - 1)
            res_txt = f"Égalité ({s_j} - {s_a}) lors de la manche {self.manche_actuelle}."

        self.plateau.nettoyer_manche()
        self.ajuster_temperature(-2)
        self.actualiser_scores()
        self.determiner_vainqueur()

        if self.etat_partie != "terminee" and self.manche_actuelle < self.manches_max:
            self.manche_actuelle += 1
            self.preparer_manche()
            self.dernier_message = f"{res_txt} Tour de {self.joueur_actif.nom}."
        else:
            self.etat_partie = "terminee"
            if self.vainqueur is None:
                victoires_j = sum(1 for _, j, a in self.historique_scores if j > a)
                victoires_a = sum(1 for _, j, a in self.historique_scores if a > j)
                if victoires_j > victoires_a:
                    self.vainqueur = self.joueur
                elif victoires_a > victoires_j:
                    self.vainqueur = self.adversaire
                else:
                    self.vainqueur = self.joueur if s_j >= s_a else self.adversaire
            self.dernier_message = f"{res_txt} Vainqueur : {self.vainqueur.nom}."

    def changer_joueur(self) -> None:
        self.joueur_actif = self._autre_joueur(self.joueur_actif)

    def determiner_vainqueur(self) -> None:
        if self.joueur.gemmes <= 0 and self.adversaire.gemmes <= 0:
            self.etat_partie = "terminee"
            self.vainqueur = self.joueur if self.joueur.score_manche >= self.adversaire.score_manche else self.adversaire
        elif self.adversaire.gemmes <= 0:
            self.vainqueur = self.joueur
            self.etat_partie = "terminee"
        elif self.joueur.gemmes <= 0:
            self.vainqueur = self.adversaire
            self.etat_partie = "terminee"
        elif self.manche_actuelle >= self.manches_max and self.joueur.a_passe and self.adversaire.a_passe:
            self.etat_partie = "terminee"
            victoires_j = sum(1 for _, j, a in self.historique_scores if j > a)
            victoires_a = sum(1 for _, j, a in self.historique_scores if a > j)
            self.vainqueur = self.joueur if victoires_j >= victoires_a else self.adversaire