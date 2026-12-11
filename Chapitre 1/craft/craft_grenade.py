"""craft_grenade.py - Loot ORANGE : grenade de la classe, ou munitions si le stock de grenades est plein."""
from .craft_commun import donnees, message

MAX_TACTIQUE = 4            # même plafond que Pilote.ramasser
MUNITIONS = 30              # munitions de l'arme de classe quand le stock de grenades est plein


def craft(p):
    d = donnees(p)
    d['orange'] += 1
    if p.nb_tactique < MAX_TACTIQUE:                                        # grenade liée à la classe
        p.nb_tactique += 1
        message(p, f"+1 {p.tactique} ({p.nb_tactique}/{MAX_TACTIQUE})")
        return True
    armes = getattr(p, 'armes', None) or []                                 # sinon : munitions
    if len(armes) > 1 and armes[1] is not armes[0] and getattr(armes[1], 'reserve', 0) is not None:
        armes[1].ajouter_munitions(MUNITIONS)
        message(p, f"Grenades au maximum : +{MUNITIONS} munitions")
        return True
    message(p, "Stock de grenades plein.")
    return False