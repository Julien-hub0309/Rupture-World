try:
    import pygame
    HAS_PYGAME = True
except ImportError:
    pygame = None
    HAS_PYGAME = False


# ==============================================================================
# 1. RÉGLAGES GLOBAUX SOURIS & CAMÉRA 3D (PROJET 2 - URSINA)
# ==============================================================================

SENSIBILITE = 40      # vitesse de rotation
SENS_ZOOM = .35       # multiplicateur de sensibilité en visée
INVERSER_Y = False
FOV = 100             # champ de vision de base
FOV_VITESSE = .8      # bonus de FOV selon la vitesse


# ==============================================================================
# 2. GESTIONNAIRE DE SOURIS 2D & SYNCHRONISATION CONFIG (PROJET 1 + PROJET 2)
# ==============================================================================

def synchroniser_config(conf):
    """Synchronise les paramètres de souris entre le dictionnaire `conf` unifié
    et les variables globales du module (`SENSIBILITE`, `INVERSER_Y`, `FOV`, etc.).
    """
    global SENSIBILITE, SENS_ZOOM, INVERSER_Y, FOV, FOV_VITESSE
    if not isinstance(conf, dict):
        return
    s = conf.get("souris", conf)
    if "sensibilite" in s:
        SENSIBILITE = float(s["sensibilite"])
    if "sens_zoom" in s:
        SENS_ZOOM = float(s["sens_zoom"])
    if "inverser_y" in s:
        INVERSER_Y = bool(s["inverser_y"])
    if "fov" in s:
        FOV = float(s["fov"])
    if "fov_vitesse" in s:
        FOV_VITESSE = float(s["fov_vitesse"])


class Souris:
    """Gestion de la souris 2D (Pygame) avec accès direct aux réglages 3D / config."""

    def __init__(self, ecran=None, conf=None):
        self.ecran = ecran
        self.conf = conf.setdefault("souris", {}) if isinstance(conf, dict) else None
        self.pos = (0, 0)
        self.clic = False
        self.bouge = False
        if conf is not None:
            synchroniser_config(conf)

    # --- Méthodes 2D (Pygame - Projet 1) ---

    def traiter(self, event):
        if not HAS_PYGAME:
            return
        if event.type == pygame.MOUSEMOTION:
            self.pos = self.ecran.vers_interne(event.pos) if self.ecran is not None else event.pos
            self.bouge = True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.pos = self.ecran.vers_interne(event.pos) if self.ecran is not None else event.pos
            self.clic = True

    def fin_image(self):
        self.clic = False
        self.bouge = False

    def survole(self, rect):
        return rect.collidepoint(self.pos)

    # --- Helpers 3D / Caméra (compatibilité Projet 2) ---

    @property
    def sensibilite(self):
        return SENSIBILITE

    @sensibilite.setter
    def sensibilite(self, val):
        global SENSIBILITE
        SENSIBILITE = float(val)
        if self.conf is not None:
            self.conf["sensibilite"] = SENSIBILITE

    @property
    def inverser_y(self):
        return INVERSER_Y

    @inverser_y.setter
    def inverser_y(self, val):
        global INVERSER_Y
        INVERSER_Y = bool(val)
        if self.conf is not None:
            self.conf["inverser_y"] = INVERSER_Y

    @property
    def fov(self):
        return FOV

    @fov.setter
    def fov(self, val):
        global FOV
        FOV = float(val)
        if self.conf is not None:
            self.conf["fov"] = FOV

    def appliquer_mouvement_3d(self, dx, dy, en_visee=False):
        """Calcule la rotation caméra (yaw, pitch) en tenant compte de SENSIBILITE,
        SENS_ZOOM et INVERSER_Y.
        """
        mult = SENSIBILITE * (SENS_ZOOM if en_visee else 1.0)
        signe_y = 1.0 if INVERSER_Y else -1.0
        return dx * mult, dy * mult * signe_y