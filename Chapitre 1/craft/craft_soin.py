"""craft_soin.py - Loot VERT : kits de soin, utilisables avec une touche."""
from .craft_commun import donnees, message

TOUCHE = 'h'                # (ancienne valeur) la vraie touche est configurable : parametres/clavier.py, action 'soin'
GAIN_VIE = 45               # comme le medikit de Pilote.ramasser
MAX_KITS = 3


def _touche():
    from parametres import clavier
    return clavier.slot_nom('soin', 0)


def craft(p):
    d = donnees(p)
    d['vert'] += 1
    if d['kits_soin'] >= MAX_KITS:
        message(p, "Kits de soin au maximum.")
        return False
    d['kits_soin'] += 1
    message(p, f"Kit de soin ({d['kits_soin']}/{MAX_KITS}) - touche {_touche()}")
    return True


def utiliser(p):
    d = donnees(p)
    if d['kits_soin'] <= 0 or not p.vivant or p.hp >= p.hp_max - 1:
        return False
    d['kits_soin'] -= 1
    p.hp = min(p.hp_max, p.hp + GAIN_VIE)
    message(p, f"Soin +{GAIN_VIE}")
    return True