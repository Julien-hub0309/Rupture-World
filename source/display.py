from __future__ import annotations

import base64
import io
import os
import tkinter as tk

# --- Imports optionnels du moteur pixel art (Pygame + PIL) ---
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

try:
    import pygame
    HAS_PYGAME = True
except ImportError:
    pygame = None
    HAS_PYGAME = False

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    Image = ImageTk = None
    HAS_PIL = False

try:
    import pixelart as px
    HAS_PIXELART = True
except ImportError:
    try:
        from assets import pixelart as px
        HAS_PIXELART = True
    except ImportError:
        px = None
        HAS_PIXELART = False


def _hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def _parse_hex(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def _lerp_rgb(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * t)),
        int(round(c1[1] + (c2[1] - c1[1]) * t)),
        int(round(c1[2] + (c2[2] - c1[2]) * t)),
    )


def _degrade_pixel(c1_hex: str, c2_hex: str, t: float, grain: int = 0) -> str:
    r1, g1, b1 = _parse_hex(c1_hex)
    r2, g2, b2 = _parse_hex(c2_hex)
    r, g, b = _lerp_rgb((r1, g1, b1), (r2, g2, b2), t)
    if grain:
        r = max(0, min(255, r + grain))
        g = max(0, min(255, g + grain))
        b = max(0, min(255, b + grain))
    return _hex((r, g, b))


PALETTES_DA = {
    "ville": {
        "label": "VILLE (REALME)",
        "sol1": _hex((216, 182, 104)),    # #d8b668
        "sol2": _hex((184, 146, 74)),     # #b8924a
        "sol3": _hex((239, 212, 140)),    # #efd48c
        "mur1": _hex((200, 88, 44)),      # #c8582c
        "mur2": _hex((142, 50, 32)),      # #8e3220
        "toit1": _hex((176, 46, 40)),     # #b02e28
        "toit2": _hex((124, 30, 34)),     # #7c1e22
        "herbe1": _hex((122, 168, 74)),   # #7aa84a
        "herbe2": _hex((88, 134, 58)),    # #58863a
        "accent": _hex((240, 160, 48)),   # #f0a030
        "lumiere": _hex((255, 216, 120)), # #ffd878
        "ombre": _hex((74, 42, 34)),      # #4a2a22
    },
    "foret": {
        "label": "FORÊT (REALME)",
        "sol1": _hex((111, 168, 74)),     # #6fa84a
        "sol2": _hex((90, 144, 64)),      # #5a9040
        "sol3": _hex((146, 194, 98)),     # #92c262
        "mur1": _hex((46, 74, 42)),       # #2e4a2a
        "mur2": _hex((28, 51, 32)),       # #1c3320
        "toit1": _hex((46, 74, 42)),      # #2e4a2a
        "toit2": _hex((28, 51, 32)),      # #1c3320
        "herbe1": _hex((63, 122, 52)),    # #3f7a34
        "herbe2": _hex((37, 80, 42)),     # #25502a
        "accent": _hex((232, 208, 64)),   # #e8d040
        "lumiere": _hex((240, 224, 128)), # #f0e080
        "ombre": _hex((20, 40, 26)),      # #14281a
    },
    "donjon": {
        "label": "DONJON (REALME & VOID)",
        "sol1": _hex((44, 58, 48)),       # #2c3a30
        "sol2": _hex((32, 42, 36)),       # #202a24
        "sol3": _hex((60, 76, 62)),       # #3c4c3e
        "mur1": _hex((74, 74, 68)),       # #4a4a44
        "mur2": _hex((34, 34, 31)),       # #22221f
        "toit1": _hex((34, 34, 31)),      # #22221f
        "toit2": _hex((18, 18, 16)),      # #121210
        "herbe1": _hex((42, 74, 44)),     # #2a4a2c
        "herbe2": _hex((26, 48, 28)),     # #1a301c
        "accent": _hex((240, 138, 48)),   # #f08a30
        "lumiere": _hex((255, 176, 80)),  # #ffb050
        "ombre": _hex((8, 10, 8)),        # #080a08
    },
    "void": {
        "label": "LE VOID",
        "sol1": _hex((28, 34, 80)),       # #1c2250
        "sol2": _hex((20, 24, 64)),       # #141840
        "sol3": _hex((44, 52, 112)),      # #2c3470
        "mur1": _hex((42, 26, 80)),       # #2a1a50
        "mur2": _hex((18, 10, 42)),       # #120a2a
        "toit1": _hex((58, 36, 120)),     # #3a2478
        "toit2": _hex((28, 16, 64)),      # #1c1040
        "herbe1": _hex((74, 58, 154)),    # #4a3a9a
        "herbe2": _hex((42, 32, 112)),    # #2a2070
        "accent": _hex((154, 96, 255)),   # #9a60ff
        "lumiere": _hex((128, 160, 255)), # #80a0ff
        "ombre": _hex((4, 3, 12)),        # #04030c
    },
}

COULEURS_RARETE = {
    "Commune": _hex((168, 162, 158)),
    "Peu commune": _hex((74, 222, 128)),
    "Rare": _hex((56, 189, 248)),
    "Très rare": _hex((192, 132, 252)),
    "Épique": _hex((251, 146, 60)),
    "Légendaire": _hex((250, 204, 21)),
}

CONTOUR = _hex((18, 14, 22))
PEAU = _hex((232, 192, 154))


# ==============================================================================
# PONT PYGAME (pixelart.py) -> TKINTER (PhotoImage)
# ==============================================================================

class PontPixelArt:
    """Convertit les `pygame.Surface` générées par `pixelart.py` en `tk.PhotoImage`
    mis en cache pour un affichage pixel-perfect dans Tkinter (sans fenêtre Pygame).
    """

    def __init__(self, master):
        self.master = master
        self.actif = HAS_PYGAME and HAS_PIXELART
        self._cache: dict[tuple, tk.PhotoImage] = {}
        if self.actif:
            try:
                if not pygame.get_init():
                    pygame.init()
                if pygame.display.get_surface() is None:
                    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
                    try:
                        pygame.display.set_mode((1, 1))
                    except Exception:
                        pass
            except Exception:
                self.actif = False

    def surface_vers_tk(self, surf, cle=None, largeur=None, hauteur=None) -> tk.PhotoImage | None:
        if not self.actif or surf is None:
            return None
        if cle is not None and cle in self._cache:
            return self._cache[cle]

        try:
            if largeur is not None and hauteur is not None:
                w, h = max(1, int(largeur)), max(1, int(hauteur))
                if surf.get_size() != (w, h):
                    surf = pygame.transform.scale(surf, (w, h))

            if HAS_PIL:
                raw = pygame.image.tostring(surf, "RGBA")
                pil_img = Image.frombytes("RGBA", surf.get_size(), raw)
                photo = ImageTk.PhotoImage(pil_img, master=self.master)
            else:
                buf = io.BytesIO()
                pygame.image.save(surf, buf, "PNG")
                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                photo = tk.PhotoImage(data=b64, master=self.master)

            if cle is not None:
                self._cache[cle] = photo
            return photo
        except Exception:
            return None

    def _spec_pour_carte(self, carte) -> tuple[str, str, int | None, bool]:
        """Détermine le type de sprite `pixelart.py` correspondant à une carte."""
        nom = (getattr(carte, "nom", "") or "").lower()
        classe = (getattr(carte, "classe_entite", "") or "").lower()
        type_c = (getattr(carte, "type_carte", "") or "").lower()
        biome = (getattr(carte, "biome", "") or "").lower()

        if "morwenna" in nom or "ronce" in nom:
            return ("boss", "reine_ronce", None, "void" in biome)
        if "aldric" in nom or "prevot" in nom or "prévôt" in nom:
            return ("boss", "prevot", None, "void" in biome)
        if "theodoric" in nom or "théodoric" in nom or "abbesse" in nom:
            return ("boss", "abbesse", None, "void" in biome)
        if "korin" in nom or "kael" in nom:
            return ("boss", "kael", None, "void" in biome)
        if "vesper" in nom or "ossian" in nom:
            return ("boss", "ossian", None, "void" in biome)
        if "vaerith" in nom or "ancre" in nom:
            return ("boss", "vaerith", None, "void" in biome)

        if "monstre" in classe or "loup" in nom or "goule" in nom or "bete" in nom or "bête" in nom or "traqueur" in nom:
            var = 1 if "hurleur" in nom else (2 if "traqueur" in nom else (3 if "bete" in nom or "bête" in nom else 0))
            return ("monstre", "monstre", var, "void" in biome)

        if "officier" in classe:
            return ("chibi", "officier", None, False)
        if "garde" in classe or "sentinelle" in nom or "hallebardier" in nom or "patrouilleur" in nom or "fondeur" in nom:
            return ("chibi", "garde_urbain", None, False)
        if "sorci" in classe or "sylphide" in nom or "chamane" in nom or "haruspice" in nom:
            return ("chibi", "sorciere", None, False)
        if "moine" in classe or "frere" in nom or "frère" in nom or "inquisiteur" in nom:
            return ("chibi", "moine", None, False)
        if "harponneur" in classe or "chasseur" in nom or "grappin" in nom:
            return ("chibi", "harponneur", None, False)

        if type_c in ("meteo", "temps_clair"):
            return ("icone", "rune", None, False)
        if type_c == "cor":
            return ("icone", "plume", None, False)
        if type_c == "relique":
            return ("icone", "talisman", None, False)
        if "baliste" in nom:
            return ("icone", "epee", None, False)

        return ("chibi", "pnj_sage", None, False)

    def sprite_carte(self, carte, echelle: int = 2, arme: bool = True) -> tk.PhotoImage | None:
        if not self.actif:
            return None
        genre, ident, var, est_void = self._spec_pour_carte(carte)
        rarete = getattr(carte, "rarete", "Commune")
        rarete_idx = px.RARETE_NOMS.index(rarete) if rarete in px.RARETE_NOMS else 1
        cle = ("carte", genre, ident, var, est_void, echelle, arme, rarete_idx)
        if cle in self._cache:
            return self._cache[cle]

        try:
            if genre == "boss":
                surf = px.boss(ident, echelle=max(2, echelle))
            elif genre == "monstre":
                surf = px.monstre(variante=var or 0, void=est_void, echelle=max(1, echelle))
            elif genre == "icone":
                col = px.RARETE_COULEURS[rarete_idx]
                ic = px.icone(ident, couleur=col, rarete=rarete_idx)
                surf = pygame.transform.scale(ic, (ic.get_width() * max(2, echelle), ic.get_height() * max(2, echelle)))
            else:
                surf = px.chibi(ident, direction="bas", frame=0, echelle=max(1, echelle), arme=arme)
            return self.surface_vers_tk(surf, cle=cle)
        except Exception:
            return None

    def tuile_biome(self, biome_cle: str, taille: int = 32, seed: int = 0) -> tk.PhotoImage | None:
        if not self.actif:
            return None
        cle = ("tuile", biome_cle, taille, seed)
        if cle in self._cache:
            return self._cache[cle]
        kind_map = {
            "ville": "pave",
            "foret": "herbe",
            "donjon": "dalle",
            "void": "void",
        }
        kind = kind_map.get(biome_cle, "dalle")
        pal_nom = biome_cle if biome_cle in px.PALETTES else "void"
        try:
            surf = px.fabriquer_tuile(kind, pal_nom, seed=seed)
            return self.surface_vers_tk(surf, cle=cle, largeur=taille, hauteur=taille)
        except Exception:
            return None

    def fond_combat_tk(self, biome_cle: str, w: int, h: int) -> tk.PhotoImage | None:
        if not self.actif:
            return None
        cle = ("fond_combat", biome_cle, int(w), int(h))
        if cle in self._cache:
            return self._cache[cle]
        monde = "void" if biome_cle == "void" else "realme"
        biome = "donjon" if biome_cle == "void" else biome_cle
        try:
            surf = px.fond_combat(biome, monde=monde, seed=7)
            return self.surface_vers_tk(surf, cle=cle, largeur=w, hauteur=h)
        except Exception:
            return None


# ==============================================================================
# DISPLAY ULTIME (PLATEAU DE CARTES + SPRITES PIXELART + DÉGRADÉS FINS)
# ==============================================================================

class Display:
    """Affichage de table de cartes combinant les sprites/tuiles/décors de `pixelart.py`
    et les dégradés pixelisés tramés, raretés et HUD intégré.
    """

    LIGNES_ORDRE = ("siege", "distance", "corps_a_corps")
    LIGNES_LABELS = {
        "corps_a_corps": "MÊLÉE",
        "distance": "DISTANCE",
        "siege": "SIÈGE",
    }

    def __init__(
        self,
        root,
        partie,
        on_jouer_carte=None,
        on_action=None,
        on_nouvelle_partie=None,
        palette=None,
        police="Courier",
        taille_police=10,
    ) -> None:
        self.root = root
        self.partie = partie
        self.on_jouer_carte = on_jouer_carte
        self.on_action = on_action
        self.on_nouvelle_partie = on_nouvelle_partie

        self.pont_px = PontPixelArt(self.root)
        self.biome_actif = "void"
        self.palette = palette or {
            "px_bg": PALETTES_DA["void"]["ombre"],
            "px_panel": PALETTES_DA["void"]["mur2"],
            "px_row_adv": PALETTES_DA["donjon"]["sol2"],
            "px_row_jou": PALETTES_DA["foret"]["sol2"],
            "px_border": PALETTES_DA["void"]["sol3"],
            "px_gold": PALETTES_DA["ville"]["lumiere"],
            "px_gold_dark": PALETTES_DA["ville"]["sol2"],
            "px_hero": PALETTES_DA["void"]["accent"],
            "px_card": PALETTES_DA["donjon"]["sol1"],
            "px_card_sel": PALETTES_DA["ville"]["sol2"],
            "px_text": _hex((243, 234, 216)),
            "px_muted": _hex((156, 143, 125)),
            "px_red": PALETTES_DA["ville"]["toit1"],
            "px_green": PALETTES_DA["foret"]["sol3"],
            "px_drop": PALETTES_DA["ville"]["accent"],
        }
        self.police = police
        self.taille_police = taille_police

        self.carte_selectionnee = None
        self._zones_main = []
        self._zones_lignes = []
        self._carte_survolee = None

        self._drag_carte = None
        self._drag_origine = None
        self._ligne_cible_survol = None
        self._a_glisse = False

        self.frame_jeu = tk.Frame(self.root, bg=self.palette["px_bg"])
        self._construire_table_de_jeu()
        self.afficher_plateau()

    def _detecter_biome_actuel(self) -> str:
        nom_camp = (getattr(self.partie.joueur.camp, "nom", "") or "").lower()
        if "vill" in nom_camp:
            return "ville"
        if "forêt" in nom_camp or "foret" in nom_camp:
            return "foret"
        if "donjon" in nom_camp:
            return "donjon"
        return "void"

    def _pal(self, cle_biome: str | None = None) -> dict[str, str]:
        return PALETTES_DA[cle_biome or self.biome_actif]

    def afficher_vue(self) -> None:
        self.biome_actif = self._detecter_biome_actuel()
        self.frame_jeu.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)
        self.rafraichir()

    def masquer_vue(self) -> None:
        self.frame_jeu.pack_forget()

    def _construire_table_de_jeu(self) -> None:
        p = self.palette
        da = self._pal("void")

        table_mid = tk.Frame(self.frame_jeu, bg=p["px_bg"])
        table_mid.pack(fill=tk.BOTH, expand=True)

        self.canvas_plateau = tk.Canvas(
            table_mid,
            bg=da["ombre"],
            highlightbackground=da["accent"],
            highlightthickness=2,
        )
        self.canvas_plateau.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        inspecteur = tk.Frame(
            table_mid,
            width=260,
            bg=da["mur2"],
            highlightbackground=da["accent"],
            highlightthickness=2,
            padx=8,
            pady=8,
        )
        inspecteur.pack(side=tk.RIGHT, fill=tk.Y)
        inspecteur.pack_propagate(False)

        titre_insp = "[ DÉTAILS · PIXEL ART ]" if self.pont_px.actif else "[ DÉTAILS & EFFETS ]"
        tk.Label(
            inspecteur,
            text=titre_insp,
            bg=da["mur2"],
            fg=da["lumiere"],
            font=(self.police, self.taille_police, "bold"),
        ).pack(anchor="w", pady=(0, 6))

        self.canvas_apercu = tk.Canvas(
            inspecteur,
            width=128,
            height=168,
            bg=da["ombre"],
            highlightbackground=da["sol3"],
            highlightthickness=2,
        )
        self.canvas_apercu.pack(pady=(0, 8))

        self.lbl_details = tk.Label(
            inspecteur,
            text="Sélectionnez ou glissez une carte.",
            bg=da["mur2"],
            fg=p["px_muted"],
            font=(self.police, self.taille_police - 1),
            wraplength=238,
            justify="left",
        )
        self.lbl_details.pack(anchor="w", fill=tk.X)

        self.canvas_main = tk.Canvas(
            self.frame_jeu,
            height=168,
            bg=da["mur2"],
            highlightbackground=da["accent"],
            highlightthickness=2,
        )
        self.canvas_main.pack(fill=tk.X, pady=(6, 6))
        self.canvas_main.bind("<Motion>", self._survol_main)
        self.canvas_main.bind("<Leave>", self._quitter_main)
        self.canvas_main.bind("<ButtonPress-1>", self._debut_drag)
        self.canvas_main.bind("<B1-Motion>", self._mouvement_drag)
        self.canvas_main.bind("<ButtonRelease-1>", self._fin_drag)

        self.canvas_drag = tk.Canvas(
            self.root,
            width=84,
            height=118,
            bg=p["px_card_sel"],
            highlightbackground=da["lumiere"],
            highlightthickness=2,
        )

        barre_cmd = tk.Frame(self.frame_jeu, bg=p["px_bg"])
        barre_cmd.pack(fill=tk.X)

        self.btn_jouer = tk.Button(
            barre_cmd,
            text="▶ JOUER CARTE",
            bg=PALETTES_DA["ville"]["accent"],
            fg=CONTOUR,
            activebackground=PALETTES_DA["ville"]["lumiere"],
            activeforeground=CONTOUR,
            font=(self.police, self.taille_police, "bold"),
            relief=tk.FLAT,
            bd=0,
            padx=12,
            pady=6,
            command=self._declencher_jouer,
        )
        self.btn_jouer.pack(side=tk.LEFT, padx=(0, 8))

        self.btn_chef = tk.Button(
            barre_cmd,
            text="♛ POUVOIR CHEF",
            bg=PALETTES_DA["void"]["mur1"],
            fg=PALETTES_DA["void"]["lumiere"],
            activebackground=PALETTES_DA["void"]["sol3"],
            activeforeground=PALETTES_DA["void"]["lumiere"],
            font=(self.police, self.taille_police, "bold"),
            relief=tk.FLAT,
            bd=0,
            padx=12,
            pady=6,
            command=lambda: self._declencher_action("utiliser_chef"),
        )
        self.btn_chef.pack(side=tk.LEFT, padx=(0, 8))

        self.btn_menu = tk.Button(
            barre_cmd,
            text="⇄ FACTIONS",
            bg=PALETTES_DA["donjon"]["sol1"],
            fg=p["px_text"],
            activebackground=PALETTES_DA["donjon"]["sol3"],
            activeforeground=p["px_text"],
            font=(self.police, self.taille_police, "bold"),
            relief=tk.FLAT,
            bd=0,
            padx=10,
            pady=6,
            command=self._declencher_menu,
        )
        self.btn_menu.pack(side=tk.LEFT)

        self.btn_passer = tk.Button(
            barre_cmd,
            text="⏭ PASSER LA MANCHE",
            bg=PALETTES_DA["ville"]["toit1"],
            fg=p["px_text"],
            activebackground=PALETTES_DA["ville"]["mur1"],
            activeforeground=p["px_text"],
            font=(self.police, self.taille_police, "bold"),
            relief=tk.FLAT,
            bd=0,
            padx=14,
            pady=6,
            command=lambda: self._declencher_action("passer"),
        )
        self.btn_passer.pack(side=tk.RIGHT)

        self.canvas_plateau.bind("<Configure>", lambda _e: self.afficher_plateau())
        self.canvas_main.bind("<Configure>", lambda _e: self.afficher_main())

    def _palette_pour_carte(self, carte) -> dict[str, str]:
        biome_txt = (getattr(carte, "biome", "") or "").lower()
        classe_txt = (getattr(carte, "classe_entite", "") or "").lower()
        if "void" in biome_txt or getattr(carte, "type_carte", "") == "relique":
            return PALETTES_DA["void"]
        if "vill" in biome_txt or "garde" in classe_txt or "officier" in classe_txt:
            return PALETTES_DA["ville"]
        if "forêt" in biome_txt or "foret" in biome_txt or "sorci" in classe_txt or "monstre" in classe_txt:
            return PALETTES_DA["foret"]
        if "donjon" in biome_txt or "moine" in classe_txt or "harponneur" in classe_txt:
            return PALETTES_DA["donjon"]
        return PALETTES_DA["void"]

    def _couleur_rarete(self, carte, da: dict[str, str]) -> str:
        rarete = getattr(carte, "rarete", None)
        if rarete in COULEURS_RARETE:
            return COULEURS_RARETE[rarete]
        if HAS_PIXELART and rarete in px.RARETE_NOMS:
            return _hex(px.RARETE_COULEURS[px.RARETE_NOMS.index(rarete)])
        est_heros = carte.type_carte == "heros" or carte.est_immunisee
        return PALETTES_DA["void"]["accent"] if est_heros else da["accent"]

    def _dessiner_degrade_pixel_zone(
        self, canvas, x0: float, y0: float, x1: float, y1: float, c_haut: str, c_bas: str, px_step: int = 6
    ) -> None:
        w = max(1, x1 - x0)
        h = max(1, y1 - y0)
        pas_y = max(3, px_step)
        pas_x = max(4, px_step * 2)
        for yy in range(0, int(h), pas_y):
            t_y = yy / max(1.0, h)
            for xx in range(0, int(w), pas_x):
                t_x = xx / max(1.0, w)
                t = (t_y * 0.75) + (t_x * 0.25)
                dither = 6 if ((xx // pas_x) + (yy // pas_y)) % 2 == 0 else -6
                col = _degrade_pixel(c_haut, c_bas, t, grain=dither)
                canvas.create_rectangle(
                    x0 + xx,
                    y0 + yy,
                    min(x1, x0 + xx + pas_x),
                    min(y1, y0 + yy + pas_y),
                    fill=col,
                    outline="",
                )

    def _dessiner_chibi_vectoriel_fin(self, canvas, carte, cx: float, cy: float, echelle: float = 1.0) -> None:
        pal = self._palette_pour_carte(carte)
        classe = (getattr(carte, "classe_entite", "") or "").lower()
        s = max(0.85, echelle)

        bw, bh = int(12 * s), int(8 * s)
        bx0, by0 = cx - bw / 2, cy + 1 * s
        self._dessiner_degrade_pixel_zone(canvas, bx0, by0, bx0 + bw, by0 + bh, pal["mur1"], pal["mur2"], px_step=2)
        canvas.create_rectangle(bx0, by0, bx0 + bw, by0 + bh, outline=CONTOUR, width=1)
        canvas.create_rectangle(cx - 1 * s, by0, cx + 1 * s, by0 + bh, fill=pal["accent"], outline="")

        hw, hh = int(14 * s), int(11 * s)
        hx0, hy0 = cx - hw / 2, cy - 9 * s
        self._dessiner_degrade_pixel_zone(
            canvas, hx0, hy0, hx0 + hw, hy0 + hh, _degrade_pixel(PEAU, "#ffffff", 0.18), PEAU, px_step=2
        )
        canvas.create_rectangle(hx0, hy0, hx0 + hw, hy0 + hh, outline=CONTOUR, width=1)
        canvas.create_rectangle(hx0, hy0, hx0 + hw, hy0 + 3 * s, fill=pal["mur2"], outline=CONTOUR, width=1)

        if "sorci" in classe:
            canvas.create_polygon(
                cx - 8 * s, hy0, cx, hy0 - 8 * s, cx + 8 * s, hy0,
                fill=PALETTES_DA["void"]["toit1"], outline=CONTOUR, width=1,
            )
        elif "garde" in classe or "officier" in classe:
            canvas.create_rectangle(
                hx0 - 1 * s, hy0 - 2 * s, hx0 + hw + 1 * s, hy0 + 2 * s,
                fill=pal["lumiere"], outline=CONTOUR, width=1,
            )
        elif "moine" in classe or "harponneur" in classe:
            canvas.create_rectangle(
                hx0 - 1 * s, hy0 - 1 * s, hx0 + hw + 1 * s, hy0 + hh,
                fill=pal["mur2"], outline=CONTOUR, width=1,
            )
            canvas.create_rectangle(cx - 4 * s, hy0 + 2 * s, cx + 4 * s, hy0 + 8 * s, fill=PEAU, outline="")

        ey = hy0 + 5 * s
        canvas.create_rectangle(cx - 4 * s, ey, cx - 2 * s, ey + 2 * s, fill=CONTOUR, outline="")
        canvas.create_rectangle(cx + 2 * s, ey, cx + 4 * s, ey + 2 * s, fill=CONTOUR, outline="")

    def _dessiner_chibi_pixel(self, canvas, carte, cx: float, cy: float, echelle: float = 1.0) -> None:
        """Priorise les sprites Chibi/Boss/Monstre/Icône de `pixelart.py`, avec repli vectoriel dégradé."""
        echelle_int = max(1, min(4, int(round(echelle * 1.4))))
        photo = self.pont_px.sprite_carte(carte, echelle=echelle_int, arme=True)
        if photo is not None:
            canvas.create_image(cx, cy, image=photo)
            return
        self._dessiner_chibi_vectoriel_fin(canvas, carte, cx, cy, echelle=echelle)

    def _dessiner_fond_fin_degrade(
        self, canvas, w: float, h: float, biome_cle: str, utiliser_decor_combat: bool = False
    ) -> None:
        da = self._pal(biome_cle)

        # 1. Décor complet de combat de `pixelart.py` (pour l'aperçu)
        if utiliser_decor_combat:
            fond_img = self.pont_px.fond_combat_tk(biome_cle, w, h)
            if fond_img is not None:
                canvas.create_image(0, 0, anchor="nw", image=fond_img)
                return

        # 2. Dégradé pixelisé tramé fin
        self._dessiner_degrade_pixel_zone(canvas, 0, 0, w, h, da["sol1"], da["ombre"], px_step=6)

        # 3. Tuiles 16x16 de `pixelart.py` superposées en motif fin + grain pixelisé
        pas = 32
        tuile_a = self.pont_px.tuile_biome(biome_cle, taille=pas, seed=1)
        tuile_b = self.pont_px.tuile_biome(biome_cle, taille=pas, seed=2)
        if tuile_a is not None and tuile_b is not None:
            for idx_y, y in enumerate(range(0, int(h), pas)):
                for idx_x, x in enumerate(range(0, int(w), pas)):
                    if (idx_x + idx_y) % 2 == 0:
                        canvas.create_image(x, y, anchor="nw", image=tuile_a)
                    else:
                        canvas.create_image(x, y, anchor="nw", image=tuile_b)

        pas_dot = 8
        for idx_y, y in enumerate(range(0, int(h), pas_dot)):
            for idx_x, x in enumerate(range(0, int(w), pas_dot)):
                if (idx_x + idx_y) % 2 == 0:
                    c_dot = _degrade_pixel(da["sol2"], da["ombre"], y / max(1.0, h), grain=5)
                    canvas.create_rectangle(x, y, x + 2, y + 2, fill=c_dot, outline="")

    def _formater_gemmes(self, gemmes: int) -> str:
        return "◆" * max(0, gemmes) + "◇" * max(0, 2 - gemmes)

    def _dessiner_carte_pixel(
        self, canvas, carte, x: float, y: float, w: int = 74, h: int = 106, selectionnee: bool = False
    ) -> None:
        p = self.palette
        da = self._palette_pour_carte(carte)
        col_rarete = self._couleur_rarete(carte, da)
        c_top = da["sol3"] if selectionnee else da["mur1"]
        c_bot = da["sol2"] if selectionnee else da["ombre"]
        epaisseur = 3 if selectionnee else 2

        canvas.create_rectangle(x + 2, y + 2, x + w + 2, y + h + 2, fill=CONTOUR, outline="")
        self._dessiner_degrade_pixel_zone(canvas, x, y, x + w, y + h, c_top, c_bot, px_step=4)
        canvas.create_rectangle(x, y, x + w, y + h, outline=col_rarete, width=epaisseur)

        taille_badge = min(19, max(14, int(min(w, h) * 0.22)))
        bx0, by0 = x + 4, y + 4
        bx1, by1 = bx0 + taille_badge, by0 + taille_badge
        canvas.create_rectangle(bx0, by0, bx1, by1, fill=CONTOUR, outline=col_rarete, width=1)

        if carte.type_carte == "heros":
            txt_force = "★"
            col_force = da["lumiere"]
        elif carte.type_carte in ("meteo", "cor", "temps_clair"):
            txt_force = "✦"
            col_force = da["lumiere"]
        else:
            txt_force = str(carte.force_actuelle)
            if carte.force_actuelle > carte.force_base:
                col_force = PALETTES_DA["foret"]["sol3"]
            elif carte.force_actuelle < carte.force_base:
                col_force = PALETTES_DA["ville"]["toit1"]
            else:
                col_force = p["px_text"]

        canvas.create_text(
            (bx0 + bx1) / 2,
            (by0 + by1) / 2,
            text=txt_force,
            fill=col_force,
            font=(self.police, max(7, self.taille_police - 1), "bold"),
        )

        if carte.capacite:
            tag_eff = carte.capacite[:6].upper()
            canvas.create_text(
                x + w - 4,
                by0 + taille_badge / 2,
                anchor="e",
                text=tag_eff,
                fill=da["lumiere"],
                font=(self.police, 6, "bold"),
            )

        if h >= 54:
            self._dessiner_chibi_pixel(canvas, carte, x + w * 0.54, y + h * 0.37, echelle=max(0.85, w / 76))

        canvas.create_text(
            x + w / 2,
            y + h * 0.70,
            text=carte.nom,
            fill=p["px_text"],
            font=(self.police, max(7, self.taille_police - 2), "bold"),
            width=max(26, w - 8),
        )

        bas_lbl = (getattr(carte, "classe_entite", "") or carte.type_carte).upper()
        if len(bas_lbl) > 12:
            bas_lbl = bas_lbl[:11] + "…"
        canvas.create_text(
            x + w / 2,
            y + h - 9,
            text=bas_lbl,
            fill=col_rarete,
            font=(self.police, 7, "bold"),
        )

    def _lignes_valides_pour_carte(self, carte) -> set[str]:
        if carte is None:
            return set()
        if carte.type_carte in ("temps_clair", "cor"):
            return set(self.partie.plateau.LIGNES)
        if carte.ligne == "polyvalent":
            return {"corps_a_corps", "distance"}
        if carte.ligne in self.partie.plateau.LIGNES:
            return {carte.ligne}
        return {"corps_a_corps"}

    def afficher_plateau(self) -> None:
        p = self.partie
        pal = self.palette
        da = self._pal()

        c = self.canvas_plateau
        c.delete("all")
        self._zones_lignes.clear()

        w = max(c.winfo_width(), 540)
        h = max(c.winfo_height(), 320)
        self._dessiner_fond_fin_degrade(c, w, h, self.biome_actif)

        hud_h = 34
        self._dessiner_degrade_pixel_zone(c, 0, 0, w, hud_h, da["mur1"], da["mur2"], px_step=4)
        c.create_line(0, hud_h, w, hud_h, fill=da["accent"], width=2)

        score_txt = (
            f"SCORE {p.joueur.nom.upper()}: {p.joueur.score_manche} [{self._formater_gemmes(p.joueur.gemmes)}]  |  "
            f"SCORE {p.adversaire.nom.upper()}: {p.adversaire.score_manche} [{self._formater_gemmes(p.adversaire.gemmes)}]"
        )
        c.create_text(
            12,
            hud_h / 2,
            anchor="w",
            text=score_txt,
            fill=pal["px_text"],
            font=(self.police, self.taille_police, "bold"),
        )

        if p.etat_partie == "terminee":
            vainqueur_nom = p.vainqueur.nom.upper() if p.vainqueur else "ÉGALITÉ"
            tour_txt = f"VAINQUEUR : {vainqueur_nom}"
            col_tour = PALETTES_DA["ville"]["lumiere"]
        else:
            tour_txt = f"TOUR ACTUEL : {p.joueur_actif.nom.upper()}"
            col_tour = PALETTES_DA["foret"]["sol3"] if p.joueur_actif == p.joueur else PALETTES_DA["ville"]["accent"]

        c.create_text(
            w - 12,
            hud_h / 2,
            anchor="e",
            text=tour_txt,
            fill=col_tour,
            font=(self.police, self.taille_police, "bold"),
        )

        lignes_cibles_drag = self._lignes_valides_pour_carte(self._drag_carte) if self._a_glisse else set()
        biomes_par_ligne = {
            "siege": "donjon",
            "distance": "foret",
            "corps_a_corps": "ville",
        }

        rangees = (
            [("adversaire", ligne) for ligne in self.LIGNES_ORDRE]
            + [("joueur", ligne) for ligne in reversed(self.LIGNES_ORDRE)]
        )
        h_jeu = max(120.0, h - hud_h)
        hauteur_rangee = h_jeu / len(rangees)
        temp_val = getattr(p, "temperature", 14)

        for idx, (camp, ligne) in enumerate(rangees):
            y0 = hud_h + idx * hauteur_rangee
            y1 = y0 + hauteur_rangee
            p_l = PALETTES_DA[biomes_par_ligne[ligne]]

            est_zone_drop_joueur = (camp == "joueur" and ligne in lignes_cibles_drag)
            est_zone_drop_active = (camp == "joueur" and ligne == self._ligne_cible_survol)

            c_top = p_l["sol3"] if est_zone_drop_active else (p_l["sol1"] if camp == "joueur" else p_l["mur1"])
            c_bot = p_l["sol2"] if camp == "joueur" else p_l["ombre"]
            self._dessiner_degrade_pixel_zone(c, 0, y0, w, y1, c_top, c_bot, px_step=5)

            outline_rangee = pal["px_drop"] if est_zone_drop_active else (
                p_l["accent"] if est_zone_drop_joueur else CONTOUR
            )
            ep_rangee = 2 if (est_zone_drop_active or est_zone_drop_joueur) else 1
            c.create_rectangle(0, y0, w, y1, outline=outline_rangee, width=ep_rangee)

            if idx == 2:
                c.create_line(0, y1, w, y1, fill=PALETTES_DA["void"]["accent"], width=2)

            joueur_obj = p.adversaire if camp == "adversaire" else p.joueur
            try:
                score_l = p.plateau.score_ligne(joueur_obj, ligne, p.joueur, temperature=temp_val)
            except TypeError:
                score_l = p.plateau.score_ligne(joueur_obj, ligne, p.joueur)

            self._dessiner_degrade_pixel_zone(c, 0, y0, 138, y1, p_l["mur1"], p_l["mur2"], px_step=4)
            c.create_rectangle(0, y0, 138, y1, outline=CONTOUR, width=1)
            c.create_text(
                10,
                y0 + hauteur_rangee * 0.30,
                anchor="w",
                text=self.LIGNES_LABELS[ligne],
                fill=p_l["lumiere"],
                font=(self.police, 8, "bold"),
            )
            c.create_text(
                10,
                y0 + hauteur_rangee * 0.64,
                anchor="w",
                text=f"PTS: {score_l}",
                fill=p_l["accent"] if score_l > 0 else pal["px_muted"],
                font=(self.police, 9, "bold"),
            )

            modifs = []
            if p.plateau.meteos_actives.get(ligne):
                modifs.append("❄MÉTEO")
            if p.plateau.cors_actifs.get(ligne):
                modifs.append("✦COR×2")
            if modifs:
                c.create_text(
                    130,
                    y0 + hauteur_rangee * 0.64,
                    anchor="e",
                    text=" ".join(modifs),
                    fill=p_l["lumiere"],
                    font=(self.police, 7, "bold"),
                )

            if camp == "joueur":
                self._zones_lignes.append((0, y0, w, y1, ligne))

            cartes = p.plateau.lignes_adversaire[ligne] if camp == "adversaire" else p.plateau.lignes_joueur[ligne]
            x_cur = 148
            carte_w = 54
            carte_h = min(int(hauteur_rangee) - 8, 68)
            y_carte = y0 + (hauteur_rangee - carte_h) / 2

            for carte in cartes:
                if x_cur + carte_w > w - 8:
                    break
                self._dessiner_carte_pixel(c, carte, x_cur, y_carte, w=carte_w, h=carte_h)
                x_cur += carte_w + 6

            if est_zone_drop_active:
                c.create_text(
                    w - 14,
                    (y0 + y1) / 2,
                    anchor="e",
                    text="[ DÉPOSER ICI ]",
                    fill=pal["px_drop"],
                    font=(self.police, 9, "bold"),
                )

        self._mettre_a_jour_boutons()

    def afficher_main(self) -> None:
        c = self.canvas_main
        c.delete("all")
        self._zones_main.clear()

        main = self.partie.joueur.main
        if self.carte_selectionnee not in main:
            self.carte_selectionnee = main[0] if main else None

        w = max(c.winfo_width(), 540)
        h = max(c.winfo_height(), 168)
        self._dessiner_fond_fin_degrade(c, w, h, self.biome_actif)

        c.create_text(
            12,
            13,
            anchor="w",
            text=f"MAIN ({len(main)}) — CLIQUER OU GLISSER SUR UNE LIGNE",
            fill=self._pal()["lumiere"],
            font=(self.police, self.taille_police - 1, "bold"),
        )

        if not main:
            c.create_text(
                w / 2,
                h / 2 + 8,
                text="Plus de cartes en main — Passez la manche.",
                fill=self.palette["px_muted"],
                font=(self.police, self.taille_police, "bold"),
            )
            self._afficher_apercu(None)
            self._mettre_a_jour_boutons()
            return

        carte_w = 76
        carte_h = 112
        espacement = 10
        total_w = len(main) * carte_w + (len(main) - 1) * espacement
        x_start = max(12, (w - total_w) / 2)

        for idx, carte in enumerate(main):
            if self._a_glisse and carte == self._drag_carte:
                continue
            est_sel = carte == self.carte_selectionnee
            est_surv = carte == self._carte_survolee
            x = x_start + idx * (carte_w + espacement)
            y = 26 if (est_sel or est_surv) else 34

            self._dessiner_carte_pixel(c, carte, x, y, w=carte_w, h=carte_h, selectionnee=est_sel)
            self._zones_main.append((x, y, x + carte_w, y + carte_h, carte))

        self._afficher_apercu(self.carte_selectionnee)
        self._mettre_a_jour_boutons()

    def _afficher_apercu(self, carte) -> None:
        self.canvas_apercu.delete("all")
        self._dessiner_fond_fin_degrade(self.canvas_apercu, 128, 168, self.biome_actif, utiliser_decor_combat=True)

        if carte is None:
            self.lbl_details.config(text="Aucune carte sélectionnée.")
            return

        self._dessiner_carte_pixel(self.canvas_apercu, carte, 24, 10, w=80, h=148, selectionnee=True)
        s = getattr(carte, "stats_rpg", {})
        effet_txt = carte.capacite or "Aucun"
        desc_txt = getattr(carte, "texte_effet", "") or ""
        lignes_txt = [
            f"NOM : {carte.nom}",
            f"POINTS : {carte.force_actuelle} (base {carte.force_base})",
            f"EFFET : {effet_txt}",
            f"DESC : {desc_txt}",
            f"CLASSE : {getattr(carte, 'classe_entite', '—')} · {getattr(carte, 'rarete', 'Commune')}",
            f"PV:{s.get('PV', 0)} MANA:{s.get('Mana', 0)} FOR:{s.get('FOR', 0)}",
            f"RES:{s.get('RES', 0)} INT:{s.get('INT', 0)} DEX:{s.get('DEX', 0)} AGI:{s.get('AGI', 0)}",
        ]
        self.lbl_details.config(text="\n".join(lignes_txt), fg=self.palette["px_text"])

    def _mettre_a_jour_boutons(self) -> None:
        actif = (
            self.partie.joueur_actif == self.partie.joueur
            and self.partie.etat_partie == "en_cours"
        )
        self.btn_jouer.config(state=tk.NORMAL if (actif and self.carte_selectionnee) else tk.DISABLED)
        chef_ok = actif and not self.partie.joueur.pouvoir_chef_utilise and self.partie.joueur.chef is not None
        self.btn_chef.config(state=tk.NORMAL if chef_ok else tk.DISABLED)
        self.btn_passer.config(state=tk.NORMAL if actif else tk.DISABLED)

    def _carte_sous_curseur(self, x: float, y: float):
        for x0, y0, x1, y1, carte in reversed(self._zones_main):
            if x0 <= x <= x1 and y0 <= y <= y1:
                return carte
        return None

    def _survol_main(self, event) -> None:
        if self._a_glisse:
            return
        carte = self._carte_sous_curseur(event.x, event.y)
        if carte != self._carte_survolee:
            self._carte_survolee = carte
            self.afficher_main()
            if carte is not None:
                self._afficher_apercu(carte)

    def _quitter_main(self, _event) -> None:
        if not self._a_glisse and self._carte_survolee is not None:
            self._carte_survolee = None
            self.afficher_main()

    def _debut_drag(self, event) -> None:
        carte = self._carte_sous_curseur(event.x, event.y)
        if carte is None:
            return
        self.carte_selectionnee = carte
        self._drag_carte = carte
        self._drag_origine = (event.x_root, event.y_root)
        self._a_glisse = False
        self.afficher_main()
        self._afficher_apercu(carte)

    def _mouvement_drag(self, event) -> None:
        if self._drag_carte is None:
            return
        actif = (
            self.partie.joueur_actif == self.partie.joueur
            and self.partie.etat_partie == "en_cours"
        )
        if not actif:
            return

        dx = abs(event.x_root - self._drag_origine[0])
        dy = abs(event.y_root - self._drag_origine[1])
        if not self._a_glisse and (dx > 8 or dy > 8):
            self._a_glisse = True
            self.afficher_main()
            self.afficher_plateau()

        if self._a_glisse:
            self.canvas_drag.delete("all")
            self._dessiner_carte_pixel(self.canvas_drag, self._drag_carte, 2, 2, w=80, h=114, selectionnee=True)
            self.canvas_drag.place(
                x=event.x_root - self.root.winfo_rootx() - 42,
                y=event.y_root - self.root.winfo_rooty() - 59,
            )

            px_x = event.x_root - self.canvas_plateau.winfo_rootx()
            px_y = event.y_root - self.canvas_plateau.winfo_rooty()
            nouvelle_ligne = None
            valides = self._lignes_valides_pour_carte(self._drag_carte)
            for x0, y0, x1, y1, ligne in self._zones_lignes:
                if x0 <= px_x <= x1 and y0 <= px_y <= y1 and ligne in valides:
                    nouvelle_ligne = ligne
                    break

            if nouvelle_ligne != self._ligne_cible_survol:
                self._ligne_cible_survol = nouvelle_ligne
                self.afficher_plateau()

    def _fin_drag(self, _event) -> None:
        if self._drag_carte is None:
            return

        carte = self._drag_carte
        ligne_deposee = self._ligne_cible_survol
        etait_drag = self._a_glisse

        self.canvas_drag.place_forget()
        self._drag_carte = None
        self._drag_origine = None
        self._ligne_cible_survol = None
        self._a_glisse = False

        if etait_drag and ligne_deposee and self.on_jouer_carte:
            self.carte_selectionnee = None
            self.on_jouer_carte(carte, ligne_choisie=ligne_deposee)
        else:
            self.rafraichir()

    def demander_ligne(self, carte) -> str:
        lignes_dispo = (
            ["corps_a_corps", "distance", "siege"]
            if carte.type_carte in ("cor", "temps_clair")
            else ["corps_a_corps", "distance"]
        )
        resultat = {"ligne": lignes_dispo[0]}

        pop = tk.Toplevel(self.root)
        pop.title("CHOIX DE LIGNE")
        pop.configure(bg=self._pal()["mur2"])
        pop.transient(self.root)
        pop.grab_set()

        tk.Label(
            pop,
            text=f"DÉPLOYER {carte.nom.upper()} :",
            bg=self._pal()["mur2"],
            fg=self._pal()["lumiere"],
            font=(self.police, self.taille_police, "bold"),
            padx=14,
            pady=10,
        ).pack()

        def choisir(l: str) -> None:
            resultat["ligne"] = l
            pop.destroy()

        for l in lignes_dispo:
            tk.Button(
                pop,
                text=self.LIGNES_LABELS[l],
                bg=self._pal()["sol2"],
                fg=self.palette["px_text"],
                font=(self.police, self.taille_police, "bold"),
                relief=tk.FLAT,
                padx=12,
                pady=6,
                command=lambda val=l: choisir(val),
            ).pack(side=tk.LEFT, padx=6, pady=(0, 12))

        self.root.wait_window(pop)
        return resultat["ligne"]

    def _declencher_jouer(self) -> None:
        if self.carte_selectionnee and self.on_jouer_carte:
            carte = self.carte_selectionnee
            self.carte_selectionnee = None
            self.on_jouer_carte(carte, ligne_choisie=None)

    def _declencher_action(self, action: str) -> None:
        if self.on_action:
            self.on_action(action)

    def _declencher_menu(self) -> None:
        if self.on_nouvelle_partie:
            self.on_nouvelle_partie()

    def afficher_actions(self) -> None:
        self._mettre_a_jour_boutons()

    def rafraichir(self) -> None:
        self.biome_actif = self._detecter_biome_actuel()
        self.afficher_plateau()
        self.afficher_main()