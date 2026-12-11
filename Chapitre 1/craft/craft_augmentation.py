"""craft_augmentation.py - Loot ROUGE x10 : amélioration de l'arme à feu de classe."""
from .craft_commun import donnees, message

PALIER = 10
# multiplicateurs appliqués aux attributs de l'Arme.
# Dans arme.py, `cadence` est le DÉLAI entre deux tirs : .83 = environ +20 % de tirs/seconde.
AUGMENTATION = {'degats': 1.35, 'cadence': .83, 'chargeur': 1.5}


def verifier(p, n_rouge):
    d = donnees(p)
    if n_rouge < PALIER or d['augmentation'] or not d['arme_classe']:
        return False
    arme = p.armes[1]
    for cle, m in AUGMENTATION.items():
        v = getattr(arme, cle, None)
        if isinstance(v, (int, float)):
            setattr(arme, cle, int(round(v * m)) if isinstance(v, int) else v * m)
    arme.munitions = arme.chargeur            # chargeur agrandi : on le remplit
    d['augmentation'] = True
    if hasattr(p, 'sur_changement_arme'):
        p.sur_changement_arme()
    message(p, "Arme à feu améliorée !")
    return True