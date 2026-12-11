"""craft_armure.py - Loot BLEU : kits d'armure, utilisables avec une touche."""
from .craft_commun import donnees, message

TOUCHE = 'b'                # (ancienne valeur : 'v' entrait en conflit avec le corps à corps) action 'armure'
ARMURE_MAX = 50             # plafond d'armure de Pilote.ramasser
MAX_KITS = 3


def _touche():
    from parametres import clavier
    return clavier.slot_nom('armure', 0)


def craft(p):
    d = donnees(p)
    d['bleu'] += 1
    if d['kits_armure'] >= MAX_KITS:
        message(p, "Kits d'armure au maximum.")
        return False
    d['kits_armure'] += 1
    message(p, f"Kit d'armure ({d['kits_armure']}/{MAX_KITS}) - touche {_touche()}")
    return True


def utiliser(p):
    d = donnees(p)
    if d['kits_armure'] <= 0 or not p.vivant or p.armure >= ARMURE_MAX:
        return False
    d['kits_armure'] -= 1
    p.armure = ARMURE_MAX
    message(p, f"Armure +{ARMURE_MAX}")
    return True