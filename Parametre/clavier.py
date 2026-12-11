import copy

try:
    import pygame
    HAS_PYGAME = True
except ImportError:
    pygame = None
    HAS_PYGAME = False

try:
    from ursina import held_keys
    HAS_URSINA = True
except ImportError:
    held_keys = {}
    HAS_URSINA = False

# (action, libellé affiché) dans l'ordre du menu
ACTIONS = [
    ('avant', 'Avancer'), ('arriere', 'Reculer'), ('gauche', 'Gauche'), ('droite', 'Droite'),
    ('haut', 'Haut'), ('bas', 'Bas'),
    ('saut', 'Saut / grimper'), ('sprint', 'Sprint'), ('glisse', 'Glisser'),
    ('tir', 'Tirer'), ('viser', 'Viser'), ('recharge', 'Recharger'),
    ('melee', 'Attaque corps a corps'),
    ('arme1', 'Arme 1'), ('arme2', 'Arme 2'), ('arme_suiv', 'Arme suivante'), ('arme_prec', 'Arme precedente'),
    ('tactique', 'Grenade / fumigene'), ('grappin', 'Grappin'),
    ('titan', 'Appeler le Titan'), ('interagir', 'Embarquer / ejecter'),
    ('soin', 'Kit de soin'), ('armure', "Kit d'armure"),
    ('ordre_suivre', 'Titan : suivre'), ('ordre_garder', 'Titan : garder'),
    ('ordre_aller', 'Titan : aller au point'), ('ordre_attaquer', 'Titan : attaquer'),
]

TOUCHES = {
    'avant': ('z', 'w'), 'arriere': ('s',), 'gauche': ('q', 'a'), 'droite': ('d',),
    'haut': ('z', 'w', 'up'), 'bas': ('s', 'down'),
    'sprint': ('left shift',), 'saut': ('space',), 'glisse': ('left control', 'c'),
    'tir': ('left mouse',), 'viser': ('right mouse',), 'recharge': ('r',),
    'titan': ('f',), 'interagir': ('e',), 'tactique': ('g',), 'grappin': ('x',),
    'arme1': ('1',), 'arme2': ('2',), 'arme_suiv': ('scroll up',), 'arme_prec': ('scroll down',),
    'melee': ('v',), 'soin': ('h',), 'armure': ('b',),
    'ordre_suivre': ('3',), 'ordre_garder': ('4',), 'ordre_aller': ('5',), 'ordre_attaquer': ('6',),
}
DEFAUT = copy.deepcopy(TOUCHES)

# Actions "maintenues" : la molette n'a pas d'état maintenu
MAINTENUES = ('avant', 'arriere', 'gauche', 'droite', 'haut', 'bas', 'sprint', 'tir', 'viser')

NOMS = {
    'left mouse': 'Clic G', 'right mouse': 'Clic D', 'middle mouse': 'Clic molette',
    'scroll up': 'Molette +', 'scroll down': 'Molette -',
    'left shift': 'Maj G', 'right shift': 'Maj D',
    'left control': 'Ctrl G', 'right control': 'Ctrl D',
    'left alt': 'Alt G', 'right alt': 'Alt D',
    'space': 'Espace', 'tab': 'Tab', 'enter': 'Entree', 'return': 'Entree',
    'backspace': 'Retour', 'up arrow': 'Haut', 'down arrow': 'Bas',
    'left arrow': 'Gauche', 'right arrow': 'Droite',
    'up': 'Haut', 'down': 'Bas', 'left': 'Gauche', 'right': 'Droite',
}

# Table de correspondance entre noms de touches Ursina et noms Pygame
_URSINA_VERS_PYGAME = {
    'left arrow': 'left',
    'right arrow': 'right',
    'up arrow': 'up',
    'down arrow': 'down',
    'enter': 'return',
}


def _vers_pygame(touche):
    """Convertit un nom de touche Ursina en nom compatible pygame.key.key_code()."""
    return _URSINA_VERS_PYGAME.get(touche, touche)


class Clavier:
    """Gestionnaire unifié supportant à la fois le mode Ursina et le mode Pygame,
    ainsi que le remapping dynamique (2 slots par action) et la synchronisation avec `conf`.
    """

    def __init__(self, conf=None, touches_defaut=None):
        self.defaut = copy.deepcopy(touches_defaut if touches_defaut is not None else DEFAUT)
        self.conf = conf if conf is not None else {"touches": copy.deepcopy(self.defaut)}
        if "touches" not in self.conf:
            self.conf["touches"] = copy.deepcopy(self.defaut)
        self.table_pygame = {}
        self.recharger()

    def recharger(self):
        """Synchronise le dictionnaire global `TOUCHES` et reconstruit la table Pygame."""
        # Complète les actions manquantes depuis self.defaut
        for action, ks in self.defaut.items():
            if action not in self.conf["touches"]:
                self.conf["touches"][action] = tuple(ks)
            else:
                self.conf["touches"][action] = tuple(self.conf["touches"][action])

        # Synchronise le dictionnaire global TOUCHES (compatibilité projet 2)
        TOUCHES.clear()
        TOUCHES.update(self.conf["touches"])

        # Reconstruit la table de lookup rapide pour Pygame (compatibilité projet 1)
        self.table_pygame = {}
        if HAS_PYGAME:
            for action, noms in self.conf["touches"].items():
                for n in noms:
                    try:
                        self.table_pygame[pygame.key.key_code(_vers_pygame(n))] = action
                    except ValueError:
                        # Ignore les entrées souris/molette non gérées par key_code
                        pass

    def touches_action(self, action):
        """Retourne le tuple de touches associées à une action."""
        if action not in self.conf["touches"]:
            self.conf["touches"][action] = tuple(self.defaut.get(action, ()))
            TOUCHES[action] = self.conf["touches"][action]
        return tuple(self.conf["touches"][action])

    # --- Détection d'événements ponctuels (Pygame & Ursina) ---

    def action(self, event):
        """Retourne l'action logique associée à un événement KEYDOWN Pygame ou un str Ursina."""
        if isinstance(event, str):
            k = normaliser(event)
            if k is None:
                return None
            for act, ks in self.conf["touches"].items():
                if k in ks:
                    return act
            return None

        if HAS_PYGAME and hasattr(event, "type"):
            if event.type == pygame.KEYDOWN:
                return self.table_pygame.get(event.key)
            if event.type == pygame.MOUSEBUTTONDOWN:
                souris_map = {1: 'left mouse', 2: 'middle mouse', 3: 'right mouse', 4: 'scroll up', 5: 'scroll down'}
                btn = souris_map.get(event.button)
                if btn:
                    for act, ks in self.conf["touches"].items():
                        if btn in ks:
                            return act
        return None

    def est(self, key, action):
        """Vérifie si l'événement `key` (str Ursina ou event Pygame) correspond à `action`."""
        if isinstance(key, str):
            k = normaliser(key)
            return k is not None and k in self.touches_action(action)
        return self.action(key) == action

    # --- Détection d'état maintenu (Pygame & Ursina) ---

    def maintenu(self, action):
        """Retourne True si l'une des touches de l'action est maintenue (Ursina ou Pygame)."""
        ks = self.touches_action(action)

        # 1. Vérification via Ursina (held_keys)
        if HAS_URSINA and any(held_keys.get(k, False) for k in ks):
            return True

        # 2. Vérification via Pygame (clavier + boutons souris)
        if HAS_PYGAME and pygame.get_init() and pygame.display.get_init():
            touches_pg = pygame.key.get_pressed()
            souris_pg = pygame.mouse.get_pressed(num_buttons=3)
            souris_idx = {'left mouse': 0, 'middle mouse': 1, 'right mouse': 2}

            for n in ks:
                if n in souris_idx:
                    if souris_pg[souris_idx[n]]:
                        return True
                else:
                    try:
                        if touches_pg[pygame.key.key_code(_vers_pygame(n))]:
                            return True
                    except ValueError:
                        pass
        return False

    tenu = maintenu  # Alias pour compatibilité avec le projet 2

    # --- Axes et directions ---

    def axe(self, plus, moins):
        """Retourne un flottant dans [-1.0, 0.0, 1.0] (utile pour déplacements 3D / Ursina)."""
        return float(self.maintenu(plus)) - float(self.maintenu(moins))

    def direction(self, mode_3d=False):
        """Retourne le vecteur de direction (dx, dy) ou (dx, dz).
        - mode_3d=False (Pygame 2D) : (droite - gauche, bas - haut)
        - mode_3d=True  (Ursina 3D) : (droite - gauche, avant - arriere)
        """
        dx = int(self.maintenu("droite")) - int(self.maintenu("gauche"))
        if mode_3d:
            dz = int(self.maintenu("avant")) - int(self.maintenu("arriere"))
            return dx, dz
        dy = int(self.maintenu("bas")) - int(self.maintenu("haut"))
        return dx, dy

    # --- Gestion du remapping (2 slots par action) ---

    def assigner(self, action, slot, touche):
        """Attribue `touche` au slot (0 ou 1) de l'action et la retire des autres actions."""
        if touche in maintenues_interdites(action):
            return False
        for a, ks in self.conf["touches"].items():
            if a != action and touche in ks:
                self.conf["touches"][a] = tuple(k for k in ks if k != touche)
        ks = list(self.touches_action(action)) + ['', '']
        ks = ks[:2]
        ks[slot] = touche
        self.conf["touches"][action] = tuple(k for k in ks if k)
        self.recharger()
        return True

    def effacer(self, action, slot):
        """Supprime la touche située dans `slot` pour `action`."""
        ks = list(self.touches_action(action))
        if 0 <= slot < len(ks):
            ks.pop(slot)
        self.conf["touches"][action] = tuple(ks)
        self.recharger()

    def slot_nom(self, action, slot):
        """Retourne le nom lisible de la touche dans `slot` (ou '---')."""
        ks = self.touches_action(action)
        return nom(ks[slot]) if 0 <= slot < len(ks) else '---'

    def reinitialiser(self):
        """Restaure toutes les touches par défaut."""
        for a, k in self.defaut.items():
            self.conf["touches"][a] = tuple(k)
        self.recharger()


# ==============================================================================
# API fonctionnelle de compatibilité (pour ne rien casser dans le projet 2)
# ==============================================================================

_clavier_defaut = Clavier()


def nom(touche):
    return NOMS.get(touche, touche.upper())


def _ks(action):
    return _clavier_defaut.touches_action(action)


def tenu(action):
    return _clavier_defaut.maintenu(action)


def axe(plus, moins):
    return _clavier_defaut.axe(plus, moins)


def normaliser(key):
    """Transforme un évènement input() Ursina en nom de touche attribuable (ou None)."""
    if not isinstance(key, str):
        return None
    if key.endswith(' up') or key.endswith(' hold') or key.startswith('gamepad') \
            or key in ('escape', 'mouse move', 'mouse wheel'):
        return None
    return key[:-5] if key.endswith(' down') else key


def est(key, action):
    return _clavier_defaut.est(key, action)


def maintenues_interdites(action):
    """Pas de molette sur une action maintenue (elle n'a pas d'état 'enfoncé')."""
    return ('scroll up', 'scroll down') if action in MAINTENUES else ()


MAINTENUES_INTERDITES = maintenues_interdites


def assigner(action, slot, touche):
    return _clavier_defaut.assigner(action, slot, touche)


def effacer(action, slot):
    _clavier_defaut.effacer(action, slot)


def slot_nom(action, slot):
    return _clavier_defaut.slot_nom(action, slot)


def reinitialiser():
    _clavier_defaut.reinitialiser()