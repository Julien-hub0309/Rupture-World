"""Fenêtre principale Void Punk Gwent avec sélection de faction."""

from __future__ import annotations
import tkinter as tk
from src.display import Display, PALETTES_DA


class Ui:
    def __init__(self, partie, factions_disponibles=None, on_demarrer_faction=None) -> None:
        self.partie = partie
        self.factions_disponibles = factions_disponibles or []
        self.on_demarrer_faction = on_demarrer_faction
        self._job_ia = None

        self.root = tk.Tk()
        self.root.title("VOID PUNK — JEU DE CARTES")
        self.root.geometry("1080x740")
        self.root.minsize(900, 650)

        void_pal = PALETTES_DA["void"]
        ville_pal = PALETTES_DA["ville"]
        self.palette_couleurs = {
            "px_bg": void_pal["ombre"],
            "px_panel": void_pal["mur2"],
            "px_row_adv": PALETTES_DA["donjon"]["sol2"],
            "px_row_jou": PALETTES_DA["foret"]["sol2"],
            "px_border": void_pal["sol3"],
            "px_gold": ville_pal["lumiere"],
            "px_gold_dark": ville_pal["sol2"],
            "px_hero": void_pal["accent"],
            "px_card": void_pal["mur1"],
            "px_card_sel": ville_pal["sol2"],
            "px_text": "#f3ead8",
            "px_muted": "#9c8f7d",
            "px_red": ville_pal["toit1"],
            "px_green": PALETTES_DA["foret"]["sol3"],
            "px_drop": ville_pal["accent"],
        }
        self.root.configure(bg=self.palette_couleurs["px_bg"])
        self.police = "Courier"
        self.taille_police = 10
        self.ecran_actuel = "selection_faction" if self.factions_disponibles else "partie"

        self.frame_menu = tk.Frame(self.root, bg=self.palette_couleurs["px_bg"])
        self._construire_ecran_faction()

        self.display = Display(
            self.root,
            self.partie,
            on_jouer_carte=self._jouer_carte_depuis_ui,
            on_action=self.action_selectionnee,
            on_nouvelle_partie=self.afficher_ecran_faction,
            palette=self.palette_couleurs,
            police=self.police,
            taille_police=self.taille_police,
        )

        if self.ecran_actuel == "selection_faction":
            self.afficher_ecran_faction()
        else:
            self.afficher_ecran_partie()

    def _construire_ecran_faction(self) -> None:
        p = self.palette_couleurs
        void_pal = PALETTES_DA["void"]
        cadre = tk.Frame(
            self.frame_menu,
            bg=p["px_panel"],
            highlightbackground=void_pal["accent"],
            highlightthickness=2,
            padx=24,
            pady=24,
        )
        cadre.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            cadre,
            text="✦ VOID PUNK — JEU DE CARTES ✦",
            bg=p["px_panel"],
            fg=p["px_gold"],
            font=(self.police, 18, "bold"),
        ).pack(pady=(0, 6))

        tk.Label(
            cadre,
            text="CHOISISSEZ VOTRE CAMP",
            bg=p["px_panel"],
            fg=void_pal["lumiere"],
            font=(self.police, 11, "bold"),
        ).pack(pady=(0, 18))

        rangee_cartes = tk.Frame(cadre, bg=p["px_panel"])
        rangee_cartes.pack()

        for camp in self.factions_disponibles:
            carte_f = tk.Frame(
                rangee_cartes,
                width=290,
                height=225,
                bg=p["px_card"],
                highlightbackground=p["px_gold"],
                highlightthickness=2,
                padx=14,
                pady=14,
            )
            carte_f.pack(side=tk.LEFT, padx=10)
            carte_f.pack_propagate(False)

            chef_nom = camp.heros_disponibles[0].nom if camp.heros_disponibles else "Aucun"
            tk.Label(
                carte_f,
                text=camp.nom.upper(),
                bg=p["px_card"],
                fg=p["px_gold"],
                font=(self.police, 11, "bold"),
                wraplength=255,
            ).pack(anchor="w")

            tk.Label(
                carte_f,
                text=f"Chef : {chef_nom}",
                bg=p["px_card"],
                fg=void_pal["lumiere"],
                font=(self.police, 9, "bold"),
                wraplength=255,
            ).pack(anchor="w", pady=(6, 4))

            tk.Label(
                carte_f,
                text=f"Bonus : {camp.bonus_faction or '—'}",
                bg=p["px_card"],
                fg=p["px_text"],
                font=(self.police, 9),
                wraplength=255,
                justify="left",
            ).pack(anchor="w", pady=(0, 12))

            tk.Button(
                carte_f,
                text="▶ DÉPLOYER",
                bg=p["px_gold"],
                fg=p["px_bg"],
                font=(self.police, 10, "bold"),
                relief=tk.FLAT,
                padx=12,
                pady=6,
                command=lambda c=camp: self._valider_faction(c),
            ).pack(side=tk.BOTTOM, anchor="w")

    def _annuler_job_ia(self) -> None:
        if self._job_ia is not None:
            try:
                self.root.after_cancel(self._job_ia)
            except tk.TclError:
                pass
            self._job_ia = None

    def _planifier_tour_ia(self) -> None:
        self._annuler_job_ia()
        if self.ecran_actuel != "partie":
            return
        if self.partie.etat_partie == "en_cours" and self.partie.joueur_actif.est_ia:
            self._job_ia = self.root.after(450, self._etape_ia)

    def _etape_ia(self) -> None:
        self._job_ia = None
        if self.ecran_actuel != "partie":
            return
        if self.partie.jouer_tour_ia_unique():
            self.display.rafraichir()
            self._planifier_tour_ia()

    def _valider_faction(self, camp) -> None:
        self._annuler_job_ia()
        if self.on_demarrer_faction:
            self.on_demarrer_faction(camp)
        self.afficher_ecran_partie()

    def afficher_ecran_faction(self) -> None:
        self._annuler_job_ia()
        self.ecran_actuel = "selection_faction"
        self.display.masquer_vue()
        self.frame_menu.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

    def afficher_ecran_partie(self) -> None:
        self._annuler_job_ia()
        self.ecran_actuel = "partie"
        self.frame_menu.pack_forget()
        self.display.partie = self.partie
        self.display.afficher_vue()
        self._planifier_tour_ia()

    def afficher_plateau(self) -> None:
        self.display.afficher_plateau()

    def afficher_actions(self) -> None:
        self.display.afficher_actions()

    def _resoudre_ligne(self, carte, ligne_choisie=None):
        if carte is None:
            return None
        if ligne_choisie in ("corps_a_corps", "distance", "siege"):
            return ligne_choisie
        if carte.ligne == "polyvalent" or carte.type_carte == "cor":
            return self.display.demander_ligne(carte)
        return carte.ligne

    def _jouer_carte_depuis_ui(self, carte, ligne_choisie=None) -> None:
        if self.partie.joueur_actif != self.partie.joueur:
            return
        ligne = self._resoudre_ligne(carte, ligne_choisie=ligne_choisie)
        self.partie.executer_action("jouer_carte", carte, ligne_choisie=ligne)
        self.rafraichir()
        self._planifier_tour_ia()

    def action_selectionnee(self, action: str) -> None:
        if self.partie.joueur_actif != self.partie.joueur:
            return
        if action == "jouer_carte":
            carte = self.display.carte_selectionnee or (
                self.partie.joueur.main[0] if self.partie.joueur.main else None
            )
            ligne = self._resoudre_ligne(carte)
            self.partie.executer_action("jouer_carte", carte, ligne_choisie=ligne)
        elif action == "utiliser_chef":
            self.partie.executer_action("utiliser_chef")
        elif action == "passer":
            self.partie.executer_action("passer")
        self.rafraichir()
        self._planifier_tour_ia()

    def rafraichir(self) -> None:
        self.display.rafraichir()

    def run(self) -> None:
        self.root.mainloop()