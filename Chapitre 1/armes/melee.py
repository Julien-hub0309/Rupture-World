"""melee.py - Corps à corps : COUTEAU (pilote) et ÉPÉE (Titan, à la place du couteau).

Règles :
  couteau  - zombie normal : 1 coup | zombie géant : 34 dégâts | pilote : 3 coups | Titan : égratignure
  épée     - zombie normal : 1 coup | zombie géant : 4 coups   | pilote : 2 coups | Titan : 5 coups
L'épée frappe en arc devant le Titan (jusqu'à 5 cibles), le couteau touche la cible la plus proche.
Le coup est silencieux (il n'attire pas les zombies spéciaux)."""
import math
from ursina import Vec3, Color, camera
from partie import etat as E
from partie import effets as FX

NOM_COUTEAU = 'Couteau'
NOM_EPEE = 'Épée'
COUPS_PILOTE = 3            # couteau -> pilote
COUPS_EPEE_PILOTE = 2
COUPS_TITAN = 5             # épée -> Titan
COUPS_EPEE_GEANT = 4
DEGATS_COUTEAU_GEANT = 34
DEGATS_COUTEAU_TITAN = 12

PORTEE_COUTEAU = 3.0        # mètres (bord de la cible)
PORTEE_EPEE = 7.0
COS_COUTEAU = .45           # ~63 degrés de chaque côté
COS_EPEE = .25              # ~75 degrés : large balayage


# ------------------------------------------------------------ compatibilité ---
def degats_contre(cible, source, n):
    """Ancien point d'entrée (appelé par damage()). Les dégâts de mêlée sont maintenant calculés
    dans coup() : on renvoie n tel quel."""
    return n


def est_epee(p):
    """Un pilote embarqué dans son Titan, ou le Titan lui-même, frappe à l'épée."""
    return getattr(p, 'mode', None) == 'titan' or getattr(p, 'est_titan', False)


def _facteur_degats(cible):
    """Réduction subie par la cible (Titan -30 %, pilote dans son Titan -20 %) : on la compense
    pour que « 5 coups d'épée » soit exact."""
    if getattr(cible, 'est_titan', False):
        return .7
    if getattr(cible, 'mode', 'pilot') == 'titan':
        return .8
    return 1.0


def _est_gros(cible):
    return getattr(cible, 'est_titan', False) or getattr(cible, 'mode', 'pilot') == 'titan'


def degats_melee(cible, epee, mult=1.0):
    """Dégâts bruts d'UN coup de couteau / d'épée sur `cible`."""
    if getattr(cible, 'est_zombie', False):
        if getattr(cible, 'geant', False):
            if epee:
                return math.ceil(cible.hp_max / COUPS_EPEE_GEANT) * mult
            return DEGATS_COUTEAU_GEANT * mult
        return cible.hp + 1                                   # mort instantanée
    if _est_gros(cible):
        n = math.ceil(400 / COUPS_TITAN) if epee else DEGATS_COUTEAU_TITAN       # un Titan a 400 PV
        return n * mult / _facteur_degats(cible)
    hp_max = getattr(cible, 'hp_max', 100)
    return math.ceil(hp_max / (COUPS_EPEE_PILOTE if epee else COUPS_PILOTE)) * mult


# ----------------------------------------------------------------- sélection ---
def cibles_zone(p, origin, direction, portee, cos_min, bas, haut, maxi):
    """Cibles dans l'arc de frappe : (distance au bord, cible), triées de la plus proche à la plus lointaine."""
    fwd = Vec3(direction.x, 0, direction.z)
    fl = fwd.length()
    fwd = fwd * (1 / fl) if fl > 1e-6 else Vec3(0, 0, 1)
    amis = {p, E.proprietaire(p)}
    for a in list(amis):
        t = getattr(a, 'titan', None)
        if t is not None:
            amis.add(t)
    res = []
    for c in E.toutes_cibles():
        if c in amis:
            continue
        dx, dz = c.x - origin.x, c.z - origin.z
        dh = math.hypot(dx, dz)
        d = dh - c.r
        if d > portee:
            continue
        cy = c.y + c.h * .5 - origin.y
        if cy < -bas or cy > haut:
            continue
        if dh > c.r + .6 and (dx * fwd.x + dz * fwd.z) / dh < cos_min:
            continue
        centre = Vec3(c.x, c.y + c.h * .55, c.z)
        if not E.visible(origin, centre):
            continue
        res.append((max(0.0, d), c))
    res.sort(key=lambda t: t[0])
    return res[:maxi]


# --------------------------------------------------------------------- coup ---
def coup(p, origin, direction, arme=None):
    """Porte un coup. Retourne le nombre de cibles touchées."""
    epee = est_epee(p) or (arme is not None and arme.nom == NOM_EPEE)
    mult = getattr(E.proprietaire(p), 'mult_melee', 1) or 1
    if epee:
        cibles = cibles_zone(p, origin, direction, PORTEE_EPEE, COS_EPEE, 8.5, 2.0, 5)
    else:
        cibles = cibles_zone(p, origin, direction, PORTEE_COUTEAU, COS_COUTEAU, 2.4, 1.4, 1)
    touche = 0
    for d, c in cibles:
        n = degats_melee(c, epee, mult)
        if getattr(c, 'est_zombie', False):
            FX.sang(Vec3(c.x, c.y + c.h * .6, c.z), 6)
        elif getattr(c, 'est_titan', False) or getattr(c, 'mode', 'pilot') == 'titan':
            FX.etincelles(Vec3(c.x, c.y + c.h * .5, c.z), Color(1, .6, .2, 1), 8)
        else:
            FX.sang(Vec3(c.x, c.y + c.h * .6, c.z), 5)
        c.damage(n, p, False)
        touche += 1
    if epee:
        FX.etincelles(origin + Vec3(direction.x, 0, direction.z).normalized() * 4 + Vec3(0, -3.2, 0),
                      Color(1, .5, .15, 1), 7, 3.5, .3, .12)
        if E.proprietaire(p) is E.joueur:
            FX.secousse(.5 if touche else .25)
    if touche and E.hud is not None and E.proprietaire(p) is E.joueur:
        E.hud.touche(False)
    return touche


# ---------------------------------------------------------- outils du joueur ---
def arme_melee(p):
    """Arme de mêlée à utiliser par `p` : épée si Titan, sinon le couteau de son équipement."""
    if est_epee(p):
        if getattr(p, '_epee', None) is None:
            from armes import epee
            p._epee = epee.creer()
        return p._epee
    for a in getattr(p, 'armes', ()):
        if getattr(a, 'melee', False):
            return a
    if getattr(p, '_couteau', None) is None:
        from armes import couteau
        p._couteau = couteau.creer()
    return p._couteau


def frapper_joueur(p):
    """Touche « corps à corps » : couteau, ou épée si le joueur pilote son Titan. True si le coup part."""
    a = arme_melee(p)
    if not getattr(p, 'vivant', False) or not a.pret():
        return False
    a.cool = a.cadence
    if hasattr(p, 'swing'):
        p.swing(a)
    coup(p, camera.world_position, camera.forward, a)
    return True


def frapper(p, origin, direction):
    """Coup de mêlée d'un pilote IA."""
    a = arme_melee(p)
    if not getattr(p, 'vivant', False) or not a.pret():
        return False
    a.cool = a.cadence
    coup(p, origin, direction, a)
    return True
