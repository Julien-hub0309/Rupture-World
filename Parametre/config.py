import copy
import json
import os

# Imports optionnels des modules du projet 2 (permet au module de fonctionner seul ou intégré)
try:
    from parametres import clavier
except ImportError:
    try:
        import clavier
    except ImportError:
        clavier = None

try:
    from parametres import souris
except ImportError:
    souris = None

try:
    from parametres import graphismes
except ImportError:
    graphismes = None


CHEMIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
FICHIER = CHEMIN  # Alias pour compatibilité avec le projet 2

# Touches par défaut fusionnées (Projet 1 + Projet 2)
_TOUCHES_DEFAUT = {
    # Déplacements & actions communes / Projet 1 (2D)
    "haut": ["z", "w", "up"],
    "bas": ["s", "down"],
    "gauche": ["q", "a", "left"],
    "droite": ["d", "right"],
    "valider": ["return", "space", "e"],
    "annuler": ["escape", "backspace", "x"],
    "menu": ["tab", "m"],
    "pouvoir": ["p", "c"],
    "courir": ["left shift", "right shift"],
    "plein_ecran": ["f11"],
    # Actions spécifiques Projet 2 (3D / FPS / Titan)
    "avant": ["z", "w"],
    "arriere": ["s"],
    "sprint": ["left shift"],
    "saut": ["space"],
    "glisse": ["left control", "c"],
    "tir": ["left mouse"],
    "viser": ["right mouse"],
    "recharge": ["r"],
    "titan": ["f"],
    "interagir": ["e"],
    "tactique": ["g"],
    "grappin": ["x"],
    "arme1": ["1"],
    "arme2": ["2"],
    "arme_suiv": ["scroll up"],
    "arme_prec": ["scroll down"],
    "melee": ["v"],
    "soin": ["h"],
    "armure": ["b"],
    "ordre_suivre": ["3"],
    "ordre_garder": ["4"],
    "ordre_aller": ["5"],
    "ordre_attaquer": ["6"],
}

DEFAUT = {
    "touches": _TOUCHES_DEFAUT,
    "souris": {
        "sensibilite": getattr(souris, "SENSIBILITE", 1.0),
        "inverser_y": getattr(souris, "INVERSER_Y", False),
        "fov": getattr(souris, "FOV", 90.0),
    },
    "graphismes": {
        # Projet 1
        "plein_ecran": False,
        "echelle": 2,
        "fps_max": getattr(graphismes, "FPS_MAX", 60),
        "ambiance": True,
        "scanlines": False,
        # Projet 2
        "qualite": getattr(graphismes, "QUALITE", "moyen"),
    },
    "audio": {
        "volume": 0.5,
        "muet": False,
    },
}


def _fusion(base, ajout):
    """Fusionne récursivement les dictionnaires de configuration."""
    for cle, val in ajout.items():
        if isinstance(val, dict) and isinstance(base.get(cle), dict):
            _fusion(base[cle], val)
        else:
            base[cle] = val
    return base


def _synchroniser_modules(conf):
    """Applique les valeurs chargées aux modules globaux du projet 2 s'ils sont présents."""
    # 1. Synchronisation clavier (avec notre clavier.py unifié)
    if clavier is not None:
        touches_json = conf.get("touches", {})
        if hasattr(clavier, "_clavier_defaut"):
            for a, k in touches_json.items():
                if isinstance(k, (list, tuple)):
                    clavier._clavier_defaut.conf["touches"][a] = tuple(str(x) for x in k)
            clavier._clavier_defaut.recharger()
        elif hasattr(clavier, "TOUCHES"):
            for a, k in touches_json.items():
                if a in clavier.TOUCHES and isinstance(k, (list, tuple)):
                    clavier.TOUCHES[a] = tuple(str(x) for x in k)

    # 2. Synchronisation souris
    if souris is not None and "souris" in conf:
        s = conf["souris"]
        if "sensibilite" in s:
            souris.SENSIBILITE = float(s["sensibilite"])
        if "inverser_y" in s:
            souris.INVERSER_Y = bool(s["inverser_y"])
        if "fov" in s:
            souris.FOV = float(s["fov"])

    # 3. Synchronisation graphismes
    if graphismes is not None and "graphismes" in conf:
        g = conf["graphismes"]
        q = g.get("qualite")
        if hasattr(graphismes, "NIVEAUX") and q in graphismes.NIVEAUX:
            graphismes.QUALITE = q
        f = g.get("fps_max")
        if hasattr(graphismes, "FPS_CHOIX") and f in graphismes.FPS_CHOIX:
            graphismes.FPS_MAX = f


def _collecter_depuis_modules(conf):
    """Récupère l'état actuel des modules du projet 2 avant sauvegarde."""
    if clavier is not None and hasattr(clavier, "TOUCHES"):
        for a, k in clavier.TOUCHES.items():
            conf.setdefault("touches", {})[a] = list(k)

    if souris is not None:
        conf.setdefault("souris", {}).update({
            "sensibilite": souris.SENSIBILITE,
            "inverser_y": souris.INVERSER_Y,
            "fov": souris.FOV,
        })

    if graphismes is not None:
        conf.setdefault("graphismes", {}).update({
            "qualite": graphismes.QUALITE,
            "fps_max": graphismes.FPS_MAX,
        })
    return conf


def charger(chemin=None):
    """Charge config.json, fusionne avec DEFAUT, synchronise les modules et retourne `conf`."""
    cible = chemin or CHEMIN
    conf = copy.deepcopy(DEFAUT)
    if clavier is not None and hasattr(clavier, "TOUCHES"):
        for a, k in clavier.TOUCHES.items():
            conf["touches"].setdefault(a, list(k))

    try:
        with open(cible, "r", encoding="utf-8") as f:
            _fusion(conf, json.load(f))
    except (OSError, ValueError):
        pass

    _synchroniser_modules(conf)
    return conf


def sauvegarder(conf=None, chemin=None):
    """Sauvegarde `conf` (ou l'état des modules globaux si `conf` est None) dans config.json."""
    cible = chemin or CHEMIN
    if conf is None:
        data = charger(cible)
        _collecter_depuis_modules(data)
    else:
        data = copy.deepcopy(conf)
        # Convertit les tuples de touches éventuels en listes sérialisables en JSON
        if "touches" in data:
            data["touches"] = {a: list(k) for a, k in data["touches"].items()}

    try:
        with open(cible, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except OSError as e:
        print("Config non sauvegardee :", e)


# Alias pour compatibilité directe avec le projet 2
sauver = sauvegarder