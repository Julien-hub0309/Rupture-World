"""craft_amelioration.py - Loot ROUGE x3 : dégâts de mêlée augmentés."""
from .craft_commun import donnees, message, uniques

PALIER = 3
BONUS_MELEE = .25          # +25 % de dégâts au corps à corps


def verifier(p, n_rouge):
    d = donnees(p)
    if n_rouge < PALIER or d['niveau_melee'] > 0:
        return False
    d['niveau_melee'] = 1
    p.mult_melee = 1 + BONUS_MELEE * d['niveau_melee']          # lu par armes/melee.py
    for a in uniques(getattr(p, 'armes', [])):                  # et l'arme de mêlée elle-même
        if getattr(a, 'melee', False) and hasattr(a, 'degats'):
            a.degats = a.degats * (1 + BONUS_MELEE)
    message(p, f"Amélioration mêlée : +{int(BONUS_MELEE * 100)} % de dégâts !")
    return True