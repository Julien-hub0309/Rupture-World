import time as T

# Imports optionnels pour permettre d'utiliser le module en mode 2D seul, 3D seul, ou hybride
try:
    import pygame
    HAS_PYGAME = True
except ImportError:
    pygame = None
    HAS_PYGAME = False

try:
    from HUD import hud
    HAS_HUD = True
except ImportError:
    hud = None
    HAS_HUD = False

try:
    from ursina import *
    HAS_URSINA = True
except ImportError:
    HAS_URSINA = False
    Entity = Button = Text = Color = application = camera = color = mouse = None

try:
    from partie import etat as E
except ImportError:
    E = None

# Résolution de `config` selon l'arborescence du projet fusionné
try:
    from parametre import config as _cfg_parametre
except ImportError:
    _cfg_parametre = None

try:
    from parametres import config as _cfg_parametres
except ImportError:
    _cfg_parametres = None

try:
    import config as _cfg_racine
except ImportError:
    _cfg_racine = None


def _get_config():
    return _cfg_parametres or _cfg_parametre or _cfg_racine


def _sauvegarder_config(conf=None):
    cfg = _get_config()
    if cfg is None:
        return
    if conf is not None and hasattr(cfg, "sauvegarder"):
        cfg.sauvegarder(conf)
    elif hasattr(cfg, "sauver"):
        cfg.sauver()
    elif hasattr(cfg, "sauvegarder"):
        cfg.sauvegarder(conf)


# ==============================================================================
# 1. MENU OPTIONS 2D - PYGAME (PROJET 1)
# ==============================================================================

if HAS_PYGAME:
    class SceneOptions:
        """Scène d'options Pygame réutilisable depuis l'écran titre et le menu pause."""

        def __init__(self, jeu):
            self.jeu = jeu
            self.menu = hud.Menu(self._libelles(), largeur=210) if HAS_HUD else None
            if self.menu is not None:
                self.menu.curseur = 0

        def _libelles(self):
            g = self.jeu.conf.setdefault("graphismes", {})
            a = self.jeu.conf.setdefault("audio", {})
            oui = lambda v: "Oui" if v else "Non"
            return [
                f"Plein écran : {oui(g.get('plein_ecran', False))}",
                f"Taille fenêtre : x{g.get('echelle', 2)}",
                f"Ambiance lumineuse : {oui(g.get('ambiance', True))}",
                f"Lignes CRT : {oui(g.get('scanlines', False))}",
                f"FPS max : {g.get('fps_max', 60) or 'illimité'}",
                f"Volume : {int(a.get('volume', 0.5) * 100)}%",
                "Retour",
            ]

        def handle(self, event, jeu):
            act = jeu.clavier.action(event)
            if act == "annuler":
                return self._sortir()
            if self.menu is None:
                return
            choix = self.menu.traiter(act, getattr(jeu, "souris", None), event)
            if choix is None:
                return

            g = jeu.conf.setdefault("graphismes", {})
            a = jeu.conf.setdefault("audio", {})
            g.setdefault("plein_ecran", False)
            g.setdefault("echelle", 2)
            g.setdefault("ambiance", True)
            g.setdefault("scanlines", False)
            g.setdefault("fps_max", 60)
            a.setdefault("volume", 0.5)

            if choix == 0:
                if hasattr(jeu, "ecran") and hasattr(jeu.ecran, "basculer_plein_ecran"):
                    jeu.ecran.basculer_plein_ecran()
                else:
                    g["plein_ecran"] = not g["plein_ecran"]
            elif choix == 1:
                g["echelle"] = g["echelle"] % 4 + 1
                if not g["plein_ecran"] and hasattr(jeu, "ecran") and hasattr(jeu.ecran, "creer_fenetre"):
                    jeu.ecran.creer_fenetre()
            elif choix == 2:
                g["ambiance"] = not g["ambiance"]
            elif choix == 3:
                g["scanlines"] = not g["scanlines"]
            elif choix == 4:
                suite = [30, 60, 120, 0]
                g["fps_max"] = suite[(suite.index(g["fps_max"]) + 1) % 4] if g["fps_max"] in suite else 60
                if hasattr(jeu, "ecran") and hasattr(jeu.ecran, "tick"):
                    pass
            elif choix == 5:
                a["volume"] = round((a["volume"] + 0.1) % 1.1, 1)
                if hasattr(jeu, "audio") and hasattr(jeu.audio, "regler"):
                    jeu.audio.regler(a["volume"])
            else:
                return self._sortir()

            self.menu.items = self._libelles()

        def _sortir(self):
            _sauvegarder_config(self.jeu.conf)
            if hasattr(self.jeu, "retour"):
                self.jeu.retour()

        def update(self, dt, jeu):
            pass

        def draw(self, surf, jeu):
            surf.fill((8, 10, 16))
            if HAS_HUD:
                hud.titre(surf, "OPTIONS", 28)
                if self.menu is not None:
                    self.menu.dessiner(surf, (135, 70))


# ==============================================================================
# 2. MENU OPTIONS 3D - URSINA (PROJET 2)
# ==============================================================================

if HAS_URSINA:
    try:
        from parametres import clavier as K, souris as S, graphismes as G
    except ImportError:
        import clavier as K
        import graphismes as G
        try:
            import souris as S
        except ImportError:
            S = None

    class OptionsMenu(Entity):
        """Menu d'options Ursina (Echap) : remapping des touches / souris / molette,
        réglages souris/caméra, qualité graphique et limite FPS.
        """

        def __init__(self, conf=None):
            super().__init__()                 # reste activé pour recevoir Echap
            self.conf = conf
            self.ouvert, self.capture, self.t_capture = False, None, 0
            self.p = Entity(parent=camera.ui, enabled=False, z=-1)
            Entity(parent=self.p, model='quad', scale=(1.75, .98), color=Color(.02, .03, .06, 1), z=.1)
            Entity(parent=self.p, model='quad', scale=(1.75, .006), y=.40, color=color.orange, z=.05)
            Text(parent=self.p, text='OPTIONS', origin=(0, 0), y=.45, scale=2, color=color.orange)
            Text(
                parent=self.p,
                text='TOUCHES  (clic sur une case, puis touche / bouton souris / molette)',
                position=(-.84, .385),
                scale=.8,
                color=color.light_gray,
            )

            self.boutons = {}
            actions = getattr(K, "ACTIONS", [])
            n = len(actions)
            lignes = max(1, (n + 1) // 2)
            for i, (action, lib) in enumerate(actions):
                col, row = divmod(i, lignes)
                x0, y = -.84 + col * .6, .32 - row * .056
                Text(parent=self.p, text=lib, position=(x0, y + .012), scale=.85)
                for slot in (0, 1):
                    b = Button(
                        parent=self.p,
                        text='',
                        position=(x0 + .33 + slot * .125, y),
                        scale=(.115, .045),
                        color=color.dark_gray,
                    )
                    b.text_size = .7
                    b.on_click = (lambda a=action, s=slot: self.demarrer_capture(a, s))
                    self.boutons[(action, slot)] = b

            # ---- réglages à droite
            Text(parent=self.p, text='SOURIS / ECRAN', position=(.40, .385), scale=.8, color=color.light_gray)
            self.vals = {}
            self.ligne('sens', 'Sensibilite', .32, lambda d: self.pas('sens', d))
            self.ligne('fov', 'Champ de vision', .245, lambda d: self.pas('fov', d))
            self.ligne('inv', 'Inverser Y', .17, lambda d: self.pas('inv', d))
            self.ligne('qual', 'Graphismes', .095, lambda d: self.pas('qual', d))
            self.ligne('fps', 'Limite FPS', .02, lambda d: self.pas('fps', d))
            Text(
                parent=self.p,
                text='(graphismes : appliques au prochain lancement)',
                position=(.40, -.03),
                scale=.6,
                color=color.gray,
            )
            self.bouton('Reinitialiser les touches', (.62, -.10), self.reinit)
            self.bouton('Fermer  (Echap)', (.62, -.19), self.fermer)
            self.bouton('Quitter le jeu', (.62, -.28), application.quit, color.hsv(0, .6, .5))
            self.info = Text(
                parent=self.p,
                origin=(0, 0),
                y=-.43,
                scale=.8,
                color=color.light_gray,
                text="Retour = effacer la case   |   Echap = annuler   |   Une touche deja utilisee est retiree de l'autre action",
            )
            self.maj()

        # ---- widgets
        def bouton(self, texte, pos, fn, col=color.dark_gray):
            b = Button(parent=self.p, text=texte, position=pos, scale=(.4, .065), color=col)
            b.text_size = .8
            b.on_click = fn
            return b

        def ligne(self, cle, lib, y, fn):
            Text(parent=self.p, text=lib, position=(.40, y + .012), scale=.85)
            for dx, sym, d in ((.58, '-', -1), (.80, '+', 1)):
                b = Button(parent=self.p, text=sym, position=(dx, y), scale=(.04, .045), color=color.dark_gray)
                b.on_click = (lambda d=d: fn(d))
            self.vals[cle] = Text(parent=self.p, text='', origin=(0, 0), position=(.69, y), scale=.9, color=color.yellow)

        # ---- valeurs
        def pas(self, cle, d):
            if cle == 'sens' and S is not None:
                S.SENSIBILITE = max(10, min(120, S.SENSIBILITE + 5 * d))
            elif cle == 'fov' and S is not None:
                S.FOV = max(70, min(120, S.FOV + 5 * d))
            elif cle == 'inv' and S is not None:
                S.INVERSER_Y = not S.INVERSER_Y
            elif cle == 'qual' and G is not None:
                niveaux = getattr(G, "NIVEAUX", ('bas', 'moyen', 'haut'))
                i = (niveaux.index(G.QUALITE) + d) % len(niveaux)
                G.QUALITE = niveaux[i]
            elif cle == 'fps' and G is not None:
                choix = getattr(G, "FPS_CHOIX", (0, 60, 90, 120, 144, 240))
                i = (choix.index(G.FPS_MAX) + d) % len(choix) if G.FPS_MAX in choix else 0
                G.FPS_MAX = choix[i]
                if hasattr(G, "appliquer_fps"):
                    G.appliquer_fps()
            self.maj()

        def maj(self):
            sens = getattr(S, "SENSIBILITE", 50)
            fov = getattr(S, "FOV", 90)
            inv = getattr(S, "INVERSER_Y", False)
            qual = getattr(G, "QUALITE", "moyen")
            fps_max = getattr(G, "FPS_MAX", 0)

            self.vals['sens'].text = f'{int(sens)}'
            self.vals['fov'].text = f'{int(fov)}'
            self.vals['inv'].text = 'Oui' if inv else 'Non'
            self.vals['qual'].text = str(qual).upper()
            self.vals['fps'].text = 'illimité' if not fps_max else str(fps_max)

            for (a, s), b in self.boutons.items():
                if self.capture == (a, s):
                    b.text, b.color = '...', color.orange
                else:
                    b.text, b.color = K.slot_nom(a, s), color.dark_gray
                b.text_size = .7

        def reinit(self):
            if hasattr(K, "reinitialiser"):
                K.reinitialiser()
            self.annuler()

        # ---- capture d'une touche
        def demarrer_capture(self, action, slot):
            self.capture, self.t_capture = (action, slot), T.time()
            self.maj()

        def annuler(self):
            self.capture = None
            self.maj()

        def input(self, key):
            if self.capture is not None:
                if key == 'left mouse down' and T.time() - self.t_capture < .25:
                    return                                  # le clic qui a ouvert la capture
                action, slot = self.capture
                if key == 'escape':
                    self.annuler()
                elif key == 'backspace':
                    K.effacer(action, slot)
                    self.annuler()
                else:
                    t = K.normaliser(key)
                    if t is not None and K.assigner(action, slot, t):
                        self.annuler()
                return
            if key == 'escape':
                self.fermer() if self.ouvert else self.ouvrir()

        # ---- ouverture / fermeture
        def ouvrir(self):
            self.ouvert = True
            self.p.enabled = True
            self.maj()
            P = getattr(E, "partie", None) if E is not None else None
            if P is not None and getattr(P, "actif", False):
                P.pause = True
            mouse.locked = False
            mouse.visible = True

        def fermer(self):
            self.ouvert, self.capture = False, None
            self.p.enabled = False
            if isinstance(self.conf, dict):
                self.conf.setdefault("touches", {}).update({a: list(k) for a, k in getattr(K, "TOUCHES", {}).items()})
                if G is not None:
                    self.conf.setdefault("graphismes", {}).update({
                        "qualite": getattr(G, "QUALITE", "moyen"),
                        "fps_max": getattr(G, "FPS_MAX", 0),
                    })
                if S is not None:
                    self.conf.setdefault("souris", {}).update({
                        "sensibilite": getattr(S, "SENSIBILITE", 50),
                        "inverser_y": getattr(S, "INVERSER_Y", False),
                        "fov": getattr(S, "FOV", 90),
                    })
            _sauvegarder_config(self.conf)
            P = getattr(E, "partie", None) if E is not None else None
            if P is not None and getattr(P, "en_cours", False) and not getattr(P, "fini", False):
                P.pause = False
                mouse.locked = True