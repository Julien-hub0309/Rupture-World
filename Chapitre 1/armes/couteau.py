from ursina import Color
from armes.arme import Arme


def creer():
    """Couteau : arme de départ. Zombie normal = 1 coup, pilote = 3 coups (règles dans armes/melee.py)."""
    return Arme('Couteau', degats=34, cadence=.55, chargeur=0, reserve=0,
                portee=3.0, dispersion=0, auto=False, recharge=0,
                zoom=None, ads_prec=1, vue=((.5, .5, 1), (.32, -.3, .62)),
                recul=0, pref=2.2, couleur_trace=Color(1, .25, .25, 1), melee=True)
