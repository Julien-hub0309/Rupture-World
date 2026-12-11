from __future__ import annotations

import os
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

ROOT = Path(__file__).resolve().parent

JEUX = [
    {
        "id": "falling_light",
        "titre": "FALLING LIGHT",
        "sous_titre": "Titanfall × Dying Light  •  FPS 3D / Parkour / Méchas",
        "description": (
            "Affrontez pilotes IA, Titans et hordes en solo ou en réseau local (LAN). "
            "Propulsé par Ursina 3D avec cycle jour/nuit et grappin."
        ),
        "fichier": "falling_light.py",
        "moteur": "Ursina 3D",
        "couleur": "#00BEFF",
        "badge": "ACTION / FPS",
    },
    {
        "id": "honored_fantasy",
        "titre": "HONORED FANTASY",
        "sous_titre": "Dishonored × Final Fantasy  •  RPG Tactique 2D",
        "description": (
            "Exploration 2D en pixel art chibi et combats tactiques au tour par tour. "
            "Infiltration, pouvoirs et équipements dans un univers sombre."
        ),
        "fichier": "honored_fantasy.py",
        "moteur": "Pygame 2D",
        "couleur": "#F59E0B",
        "badge": "RPG / TACTIQUE",
    },
    {
        "id": "void_punk",
        "titre": "VOID PUNK",
        "sous_titre": "Gestion & Survie  •  Colonie Post-Apocalyptique",
        "description": (
            "Gérez vos survivants, promulguez des lois, régulez le chauffage du Cœur "
            "et survivez aux événements durant 15 jours."
        ),
        "fichier": "void_punk.py",
        "moteur": "Tkinter / CLI",
        "couleur": "#EF4444",
        "badge": "GESTION / SURVIE",
    },
    {
        "id": "lapis",
        "titre": "LAPIS — VOID PUNK GWENT",
        "sous_titre": "Jeu de Cartes Stratégique  •  Factions & Biomes",
        "description": (
            "Choisissez votre faction (Villes, Forêts ou Donjons), déployez vos héros "
            "et maîtrisez la météo et la température du champ de bataille."
        ),
        "fichier": "lapis.py",
        "moteur": "Python UI",
        "couleur": "#10B981",
        "badge": "CARTES / STRATÉGIE",
    },
]


def trouver_python(dossier_jeu: Path) -> str:
    """Utilise le .venv local du jeu s'il existe, sinon l'interpréteur Python courant."""
    for nom_venv in (".venv", "venv"):
        venv = dossier_jeu / nom_venv
        py = venv / "Scripts" / "python.exe" if os.name == "nt" else venv / "bin" / "python"
        if py.exists():
            return str(py)
    return sys.executable


class LanceurApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hub de Jeux — Sélection")
        self.geometry("920x620")
        self.minsize(820, 560)
        self.configure(bg="#0B0F19")

        self.jeu_selectionne = JEUX[0]
        self.cartes_widgets: dict[str, dict] = {}
        self.processus_actif: subprocess.Popen | None = None

        self._construire_interface()
        self._selectionner(JEUX[0])

    def _construire_interface(self):
        # --- En-tête ---
        header = tk.Frame(self, bg="#0B0F19", pady=18, padx=28)
        header.pack(fill="x")

        tk.Label(
            header,
            text="BIBLIOTHÈQUE DE JEUX",
            font=("Segoe UI", 22, "bold"),
            fg="#F8FAFC",
            bg="#0B0F19",
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Sélectionnez un jeu pour consulter ses détails et le lancer",
            font=("Segoe UI", 10),
            fg="#94A3B8",
            bg="#0B0F19",
        ).pack(anchor="w", pady=(2, 0))

        # --- Corps principal (Grille 2x2 à gauche + Panneau détails à droite) ---
        corps = tk.Frame(self, bg="#0B0F19", padx=28, pady=6)
        corps.pack(fill="both", expand=True)

        grille = tk.Frame(corps, bg="#0B0F19")
        grille.pack(side="left", fill="both", expand=True, padx=(0, 18))
        grille.columnconfigure(0, weight=1, uniform="col")
        grille.columnconfigure(1, weight=1, uniform="col")
        grille.rowconfigure(0, weight=1, uniform="row")
        grille.rowconfigure(1, weight=1, uniform="row")

        for idx, jeu in enumerate(JEUX):
            r, c = divmod(idx, 2)
            carte = self._creer_carte(grille, jeu)
            carte.grid(row=r, column=c, sticky="nsew", padx=7, pady=7)

        # --- Panneau latéral de détails & lancement ---
        self.panneau = tk.Frame(
            corps,
            bg="#111827",
            width=300,
            padx=20,
            pady=20,
            highlightthickness=1,
            highlightbackground="#1E293B",
        )
        self.panneau.pack(side="right", fill="y", pady=7)
        self.panneau.pack_propagate(False)

        self.lbl_badge = tk.Label(
            self.panneau,
            text="",
            font=("Segoe UI", 8, "bold"),
            fg="#0B0F19",
            bg="#00BEFF",
            padx=8,
            pady=3,
        )
        self.lbl_badge.pack(anchor="w")

        self.lbl_titre = tk.Label(
            self.panneau,
            text="",
            font=("Segoe UI", 16, "bold"),
            fg="#F8FAFC",
            bg="#111827",
            wraplength=255,
            justify="left",
        )
        self.lbl_titre.pack(anchor="w", pady=(12, 4))

        self.lbl_sous_titre = tk.Label(
            self.panneau,
            text="",
            font=("Segoe UI", 9, "bold"),
            fg="#38BDF8",
            bg="#111827",
            wraplength=255,
            justify="left",
        )
        self.lbl_sous_titre.pack(anchor="w", pady=(0, 14))

        self.lbl_desc = tk.Label(
            self.panneau,
            text="",
            font=("Segoe UI", 10),
            fg="#CBD5E1",
            bg="#111827",
            wraplength=255,
            justify="left",
        )
        self.lbl_desc.pack(anchor="w", fill="x")

        # Infos techniques en bas du panneau
        bas_panneau = tk.Frame(self.panneau, bg="#111827")
        bas_panneau.pack(side="bottom", fill="x")

        self.lbl_fichier = tk.Label(
            bas_panneau,
            text="",
            font=("Consolas", 9),
            fg="#64748B",
            bg="#111827",
            anchor="w",
        )
        self.lbl_fichier.pack(fill="x", pady=(0, 12))

        self.btn_lancer = tk.Button(
            bas_panneau,
            text="▶  JOUER",
            font=("Segoe UI", 12, "bold"),
            fg="#0B0F19",
            bg="#00BEFF",
            activebackground="#38BDF8",
            activeforeground="#0B0F19",
            relief="flat",
            cursor="hand2",
            pady=10,
            command=self.lancer_jeu_selectionne,
        )
        self.btn_lancer.pack(fill="x")

        # --- Barre de statut en bas ---
        footer = tk.Frame(self, bg="#080B12", pady=10, padx=28)
        footer.pack(fill="x", side="bottom")

        self.lbl_statut = tk.Label(
            footer,
            text="Prêt • Double-cliquez sur une carte ou cliquez sur JOUER",
            font=("Segoe UI", 9),
            fg="#94A3B8",
            bg="#080B12",
        )
        self.lbl_statut.pack(side="left")

        tk.Button(
            footer,
            text="Quitter",
            font=("Segoe UI", 9),
            fg="#CBD5E1",
            bg="#1E293B",
            activebackground="#334155",
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=4,
            command=self.destroy,
        ).pack(side="right")

        # Raccourcis clavier
        self.bind("<Return>", lambda _e: self.lancer_jeu_selectionne())
        self.bind("<Escape>", lambda _e: self.destroy())

    def _creer_carte(self, parent, jeu: dict) -> tk.Frame:
        chemin = ROOT / jeu["fichier"]
        existe = chemin.exists()

        cadre = tk.Frame(
            parent,
            bg="#111827",
            padx=16,
            pady=14,
            cursor="hand2",
            highlightthickness=2,
            highlightbackground="#1E293B",
        )

        # Barre de couleur supérieure
        barre = tk.Frame(cadre, bg=jeu["couleur"], height=4)
        barre.pack(fill="x", pady=(0, 10))

        top = tk.Frame(cadre, bg="#111827")
        top.pack(fill="x")

        lbl_badge = tk.Label(
            top,
            text=jeu["badge"],
            font=("Segoe UI", 8, "bold"),
            fg=jeu["couleur"],
            bg="#1E293B",
            padx=7,
            pady=2,
        )
        lbl_badge.pack(side="left")

        etat_txt = "● Prêt" if existe else "▲ Introuvable"
        etat_col = "#22C55E" if existe else "#F87171"
        lbl_etat = tk.Label(
            top,
            text=etat_txt,
            font=("Segoe UI", 8, "bold"),
            fg=etat_col,
            bg="#111827",
        )
        lbl_etat.pack(side="right")

        lbl_titre = tk.Label(
            cadre,
            text=jeu["titre"],
            font=("Segoe UI", 13, "bold"),
            fg="#F8FAFC",
            bg="#111827",
            anchor="w",
        )
        lbl_titre.pack(fill="x", pady=(10, 3))

        lbl_sous = tk.Label(
            cadre,
            text=jeu["sous_titre"],
            font=("Segoe UI", 9),
            fg="#94A3B8",
            bg="#111827",
            wraplength=220,
            justify="left",
            anchor="w",
        )
        lbl_sous.pack(fill="x")

        lbl_moteur = tk.Label(
            cadre,
            text=f"Moteur : {jeu['moteur']}  •  {jeu['fichier']}",
            font=("Consolas", 8),
            fg="#64748B",
            bg="#111827",
            anchor="w",
        )
        lbl_moteur.pack(side="bottom", fill="x", pady=(10, 0))

        self.cartes_widgets[jeu["id"]] = {
            "cadre": cadre,
            "widgets": [cadre, top, lbl_etat, lbl_titre, lbl_sous, lbl_moteur],
            "jeu": jeu,
        }

        for w in [cadre, barre, top, lbl_badge, lbl_etat, lbl_titre, lbl_sous, lbl_moteur]:
            w.bind("<Button-1>", lambda _e, j=jeu: self._selectionner(j))
            w.bind("<Double-Button-1>", lambda _e, j=jeu: self._selectionner_et_lancer(j))

        return cadre

    def _selectionner(self, jeu: dict):
        self.jeu_selectionne = jeu
        for jid, info in self.cartes_widgets.items():
            actif = jid == jeu["id"]
            fond = "#172033" if actif else "#111827"
            bord = jeu["couleur"] if actif else "#1E293B"
            info["cadre"].configure(bg=fond, highlightbackground=bord)
            for w in info["widgets"]:
                if w is not info["cadre"]:
                    w.configure(bg=fond)

        chemin = ROOT / jeu["fichier"]
        existe = chemin.exists()

        self.lbl_badge.configure(text=jeu["badge"], bg=jeu["couleur"])
        self.lbl_titre.configure(text=jeu["titre"])
        self.lbl_sous_titre.configure(text=jeu["sous_titre"], fg=jeu["couleur"])
        self.lbl_desc.configure(text=jeu["description"])
        self.lbl_fichier.configure(text=f"Fichier : {jeu['fichier']} ({'trouvé' if existe else 'absent'})")

        if existe:
            self.btn_lancer.configure(
                state="normal",
                text=f"▶  LANCER {jeu['titre']}",
                bg=jeu["couleur"],
                activebackground=jeu["couleur"],
            )
        else:
            self.btn_lancer.configure(
                state="disabled",
                text="FICHIER INTROUVABLE",
                bg="#334155",
            )

    def _selectionner_et_lancer(self, jeu: dict):
        self._selectionner(jeu)
        self.lancer_jeu_selectionne()

    def lancer_jeu_selectionne(self):
        jeu = self.jeu_selectionne
        chemin = ROOT / jeu["fichier"]
        if not chemin.exists():
            messagebox.showerror(
                "Fichier introuvable",
                f"Impossible de trouver le fichier :\n{chemin}",
            )
            return

        if self.processus_actif and self.processus_actif.poll() is None:
            messagebox.showinfo(
                "Jeu déjà en cours",
                "Un jeu est déjà lancé. Fermez-le avant d'en démarrer un autre.",
            )
            return

        py = trouver_python(chemin.parent)
        self.lbl_statut.configure(text=f"Lancement de {jeu['titre']}...", fg=jeu["couleur"])
        self.update_idletasks()

        try:
            self.processus_actif = subprocess.Popen(
                [py, str(chemin)],
                cwd=str(chemin.parent),
            )
            self.withdraw()
            self.after(400, self._surveiller_processus)
        except Exception as exc:
            self.deiconify()
            self.lbl_statut.configure(text=f"Erreur : {exc}", fg="#EF4444")
            messagebox.showerror("Erreur de lancement", f"Échec du lancement de {jeu['titre']} :\n{exc}")

    def _surveiller_processus(self):
        if self.processus_actif is None:
            return
        code_retour = self.processus_actif.poll()
        if code_retour is None:
            self.after(400, self._surveiller_processus)
        else:
            self.processus_actif = None
            self.deiconify()
            self.lift()
            self.lbl_statut.configure(
                text=f"{self.jeu_selectionne['titre']} fermé (code {code_retour}) • Prêt",
                fg="#94A3B8",
            )


def main():
    app = LanceurApp()
    app.mainloop()


if __name__ == "__main__":
    main()