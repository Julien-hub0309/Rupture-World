"""arme.py - Classe de base de toutes les armes (joueur, bots, titans).

Une arme à feu tire par hitscan (partie.etat.hitscan) et fait du BRUIT : les zombies spéciaux
(jour) / rapaces (nuit) viennent enquêter. Une arme de mêlée (couteau, épée de Titan) passe par
armes/melee.py : aucun bruit, portée courte, dégâts spécifiques selon la cible."""
import random
from ursina import *
from partie import etat as E


class Arme:
    def __init__(self, nom, degats, cadence, chargeur, reserve,
                 portee, dispersion, auto, recharge, zoom, ads_prec,
                 vue, recul, pref, couleur_trace,
                 plombs=1, ep=.04, explosif=None, modele=None, melee=False, bruit=None):
        self.nom = nom
        self.modele = modele or nom                 # clé du modèle 3D (armes/modeles.py)
        self.degats = degats
        self.cadence = cadence                      # délai (s) entre deux tirs
        self.chargeur = chargeur
        self.munitions = chargeur
        self.reserve = reserve                      # None = munitions infinies
        self.portee = portee
        self.dispersion = dispersion
        self.auto = auto
        self.t_recharge = recharge
        self.zoom = zoom
        self.ads_prec = ads_prec
        self.vue = vue
        self.recul = recul
        self.pref = pref                            # distance de combat préférée des bots
        self.couleur_trace = couleur_trace
        self.plombs = plombs
        self.ep = ep
        self.explosif = explosif
        self.melee = melee
        self.titan = False
        self.cool = self.rech = 0.0
        # rayon du bruit d'un tir (0 = silencieux)
        self.bruit = (0 if melee else E.RAYON_BRUIT_TIR) if bruit is None else bruit

    # ---- état
    def update(self, dt):
        self.cool -= dt
        if self.rech > 0:
            self.rech -= dt
            if self.rech <= 0:
                self._fin_recharge()

    def pret(self):
        return self.cool <= 0 and self.rech <= 0

    def recharger(self):
        if self.melee or self.rech > 0 or self.munitions >= self.chargeur:
            return False
        if self.reserve is not None and self.reserve <= 0:
            return False
        self.rech = self.t_recharge
        return True

    def _fin_recharge(self):
        besoin = self.chargeur - self.munitions
        if self.reserve is None:
            self.munitions = self.chargeur
        else:
            pris = min(besoin, self.reserve)
            self.munitions += pris
            self.reserve -= pris

    def ajouter_munitions(self, n):
        if self.reserve is not None and not self.melee:
            self.reserve += int(n)

    # ---- tir
    def tirer(self, owner, origin, d, debut=None, zoomed=False):
        if not self.pret():
            return False
        if self.melee:                                   # couteau / épée : coup au corps à corps
            from armes import melee
            self.cool = self.cadence
            melee.coup(owner, origin, d, self)
            return True
        if self.munitions <= 0:
            self.recharger()
            return False
        self.munitions -= 1
        self.cool = self.cadence
        base = E.norm(d)
        droite = Vec3(base.z, 0, -base.x)
        droite = E.norm(droite) if droite.length() > 1e-6 else Vec3(1, 0, 0)
        haut = E.norm(base.cross(droite))
        sp = self.dispersion * (self.ads_prec if zoomed else 1)
        for _ in range(self.plombs):
            dd = base + droite * random.uniform(-sp, sp) + haut * random.uniform(-sp, sp)
            E.hitscan(owner, origin, dd, self.portee, self.degats,
                      explosif=self.explosif, debut=debut, couleur=self.couleur_trace, ep=self.ep)
        if self.bruit:
            E.bruit(origin, self.bruit * (1.3 if self.titan else 1))
        return True
