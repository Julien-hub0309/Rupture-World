from ursina import Color
from armes.arme import Arme


def creer():
    """Épée du Titan : remplace le couteau quand le pilote est (ou que son Titan se bat) en version Titan.
    Zombie = 1 coup, pilote = 2 coups, Titan = 5 coups (règles dans armes/melee.py)."""
    a = Arme('Épée', degats=120, cadence=.9, chargeur=0, reserve=0,
             portee=7.0, dispersion=0, auto=False, recharge=0,
             zoom=None, ads_prec=1, vue=((.5, .5, 1), (.9, -.75, 1.5)),
             recul=0, pref=5, couleur_trace=Color(1, .35, .1, 1), melee=True)
    a.titan = True
    return a
