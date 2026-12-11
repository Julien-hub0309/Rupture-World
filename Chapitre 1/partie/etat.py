import math
import random
from ursina import *
from partie import effets as FX

# ---- Règles du cahier des charges ---------------------------------------
DUREE_PARTIE = 600        # 10 min
NB_PILOTES = 10
NB_ZOMBIES = 50           # (ancien réglage, gardé pour compatibilité)
COUT_TITAN = 50           # points dépensés pour appeler un Titan
COUT_RESPAWN = 100         # points pour éviter la mort définitive
DELAI_RESPAWN_ZOMBIE = 4
DEMI_MAP = 180
CELL = 12                 # taille d'une case de la grille de collision

# ---- Registres partagés --------------------------------------------------
boxes, grille = [], {}
pilotes, zombies, titans, loots, fumees, spawns = [], [], [], [], [], []
RAYON_BRUIT_TIR = 90      # portée par défaut du bruit d'un coup de feu (attire les zombies spéciaux)
acces_toit = []           # escaliers praticables par bots/zombies : dict(base, pts, toit, y)
partie = joueur = hud = ciel = menu = menu_classe = options = None


# ---- Petits outils -------------------------------------------------------
def norm(v):
    l = v.length()
    return v * (1.0 / l) if l > 1e-9 else Vec3(0, 0, 1)


def proprietaire(src):
    """Un Titan appartient à un pilote : les points vont au pilote."""
    return getattr(src, 'owner', src)


def msg(texte):
    if hud is not None:
        hud.msg(texte)


# ---- Monde : boîtes AABB (x0, x1, z0, z1, y0, y1) -------------------------
def ajouter_box(x0, x1, z0, z1, y0, y1):
    b = (x0, x1, z0, z1, y0, y1)
    boxes.append(b)
    for i in range(int(x0 // CELL), int(x1 // CELL) + 1):
        for j in range(int(z0 // CELL), int(z1 // CELL) + 1):
            grille.setdefault((i, j), []).append(b)
    return b


def hits(x, y, z, r, h):
    """Retourne le haut (y1) de la boîte la plus haute touchée par un cylindre
    (centre x,z ; rayon r ; du pied y à y+h), ou None.  (chemin chaud : appelé par tous les bots)"""
    best = None
    get = grille.get
    xm, xp, zm, zp, yh = x - r, x + r, z - r, z + r, y + h
    i0, i1, j0, j1 = int(xm // CELL), int(xp // CELL), int(zm // CELL), int(zp // CELL)
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            cell = get((i, j))
            if cell:
                for b in cell:
                    if xp > b[0] and xm < b[1] and zp > b[2] and zm < b[3] and y < b[5] and yh > b[4]:
                        if best is None or b[5] > best:
                            best = b[5]
    return best


def _ray_box(o, d, b):
    x0, x1, z0, z1, y0, y1 = b
    tmin, tmax = 0.0, 1e9
    for oo, dd, lo, hi in ((o.x, d.x, x0, x1), (o.y, d.y, y0, y1), (o.z, d.z, z0, z1)):
        if abs(dd) < 1e-9:
            if oo < lo or oo > hi:
                return None
        else:
            t1, t2 = (lo - oo) / dd, (hi - oo) / dd
            if t1 > t2:
                t1, t2 = t2, t1
            tmin, tmax = max(tmin, t1), min(tmax, t2)
            if tmin > tmax:
                return None
    return tmin


def ray_world(o, d, portee):
    """Distance au premier obstacle (sol ou bâtiment) sur le rayon, max `portee`.
    Parcourt uniquement les cases de la grille traversées par le rayon (DDA)."""
    best = portee
    if d.y < -1e-6:
        t = -o.y / d.y
        if 0 < t < best:
            best = t
    inf = 1e18
    ci, cj = int(o.x // CELL), int(o.z // CELL)
    si, sj = (1 if d.x > 0 else -1), (1 if d.z > 0 else -1)
    tdx = CELL / abs(d.x) if abs(d.x) > 1e-9 else inf
    tdz = CELL / abs(d.z) if abs(d.z) > 1e-9 else inf
    tmx = (((ci + (1 if si > 0 else 0)) * CELL - o.x) / d.x) if abs(d.x) > 1e-9 else inf
    tmz = (((cj + (1 if sj > 0 else 0)) * CELL - o.z) / d.z) if abs(d.z) > 1e-9 else inf
    vus, t = set(), 0.0
    while t <= best:
        for b in grille.get((ci, cj), ()):
            k = id(b)
            if k in vus:
                continue
            vus.add(k)
            tt = _ray_box(o, d, b)
            if tt is not None and tt < best:
                best = tt
        if tmx >= inf and tmz >= inf:
            break
        if tmx < tmz:
            t = tmx
            ci += si
            tmx += tdx
        else:
            t = tmz
            cj += sj
            tmz += tdz
    return best


def ray_cyl(o, d, cx, cz, cy, r, h):
    """Intersection rayon / cylindre vertical. Retourne la distance ou None."""
    ox, oz = o.x - cx, o.z - cz
    a = d.x * d.x + d.z * d.z
    if a < 1e-8:
        return None
    b = 2 * (ox * d.x + oz * d.z)
    c = ox * ox + oz * oz - r * r
    disc = b * b - 4 * a * c
    if disc < 0:
        return None
    s = math.sqrt(disc)
    t = (-b - s) / (2 * a)
    if t < 0:
        t = (-b + s) / (2 * a)
        if t < 0:
            return None
    y = o.y + d.y * t
    return t if cy <= y <= cy + h else None


def _dist_seg(a, b, c):
    ab = b - a
    l2 = ab.dot(ab)
    if l2 < 1e-9:
        return (c - a).length()
    t = max(0.0, min(1.0, (c - a).dot(ab) / l2))
    return (c - (a + ab * t)).length()


def visible(a, b):
    """Ligne de vue entre deux points (bâtiments + fumigènes)."""
    d = b - a
    l = d.length()
    if l < .1:
        return True
    d = d * (1.0 / l)
    if ray_world(a, d, l) < l - .3:
        return False
    for f in fumees:
        if _dist_seg(a, b, f.position) < f.rayon * .9:
            return False
    return True


# ---- Bruit : les armes à feu attirent les zombies spéciaux -------------------------
def bruit(pos, rayon=RAYON_BRUIT_TIR):
    """À appeler à chaque coup de feu / explosion. Jour : attire les zombies spéciaux ;
    nuit : attire les rapaces (voir ECOUTE_BRUIT dans bot/zombie_*.py)."""
    px, pz = pos.x, pos.z
    r2 = rayon * rayon
    for z in list(zombies):
        if z.vivant and z.ECOUTE_BRUIT and (z.x - px) ** 2 + (z.z - pz) ** 2 < r2:
            z.alerter(pos)


# ---- Cibles / dégâts -------------------------------------------------------
def toutes_cibles():
    return ([p for p in pilotes if p.vivant and not p.elimine]
            + list(zombies)
            + [t for t in titans if t.vivant and t.state == 'ready'])


def trace(a, b, col=color.yellow, ep=.04, dur=.05):
    l = distance(a, b)
    if l < .5:
        return
    t = Entity(ignore=True, model='cube', color=col, scale=(ep, ep, l), position=(a + b) * .5)
    t.look_at(b)
    destroy(t, delay=dur)


def boom(pos, taille, dur=.35, col=color.orange):
    FX.explosion(pos, taille, col)


def explode(pos, rayon, degats, source=None, ignore=()):
    prop = proprietaire(source)
    for c in toutes_cibles():
        if c is source or c in ignore:
            continue
        centre = Vec3(c.x, c.y + c.h * .5, c.z)
        dd = max(0.0, distance(centre, pos) - c.r)
        if dd < rayon:
            n = degats * max(.25, 1 - dd / rayon)
            if c is prop:
                n *= .5
            c.damage(n, source)
    boom(pos, rayon * 1.6, .3)
    bruit(pos, 55 + rayon * 4)
    if joueur is not None:
        FX.secousse(max(0, 1 - distance(joueur.position, pos) / 35) * rayon * .12)


def hitscan(owner, origin, d, portee, degats, explosif=None, debut=None,
            couleur=color.yellow, ep=.04):
    """Tir instantané : touche le premier pilote/zombie/titan ou mur.
    Retourne (point_final, cible, tete)."""
    d = norm(d)
    amis = {owner, proprietaire(owner)}
    for a in list(amis):
        t = getattr(a, 'titan', None)
        if t is not None:
            amis.add(t)
    tm = ray_world(origin, d, portee)
    cible = None
    for c in toutes_cibles():
        if c in amis:
            continue
        t = ray_cyl(origin, d, c.x, c.z, c.y, c.r, c.h)
        if t is not None and t < tm:
            tm, cible = t, c
    fin = origin + d * tm
    tete = False
    if cible is not None:
        gros = getattr(cible, 'est_titan', False) or getattr(cible, 'mode', 'pilot') == 'titan'
        tete = (not gros) and fin.y > cible.y + cible.h * .8
        if degats > 0:
            cible.damage(degats * (1.5 if tete else 1), owner, tete)
        if hud is not None and proprietaire(owner) is joueur:
            hud.touche(tete)
    if explosif and (cible is not None or tm < portee - 1e-3):
        explode(fin - d * .15, explosif[0], explosif[1], owner)
    trace(debut if debut is not None else origin, fin, couleur, ep)
    titan_tire = getattr(owner, 'est_titan', False)
    if debut is not None and (titan_tire or proprietaire(owner) is not joueur):
        FX.flash(debut, .45 if titan_tire else .2)
    if cible is None:
        if tm < portee - 1e-3:
            FX.impact(fin)
    elif getattr(cible, 'est_titan', False):
        FX.etincelles(fin, color.orange, 4)
    elif getattr(cible, 'mode', None) == 'pilot':
        FX.sang(fin, 4)
    return fin, cible, tete


# ---- Placement ----------------------------------------------------------------
def point_libre(rayon=1.0, loin_de=(), dmin=0, essais=80):
    for _ in range(essais):
        x = random.uniform(-DEMI_MAP + 6, DEMI_MAP - 6)
        z = random.uniform(-DEMI_MAP + 6, DEMI_MAP - 6)
        if hits(x, 0, z, rayon, 3) is not None:
            continue
        if all(math.hypot(x - p.x, z - p.z) >= dmin for p in loin_de):
            return Vec3(x, 0, z)
    return Vec3(0, 0, 0)


def spawn_loin():
    """Point de spawn le plus éloigné des pilotes vivants."""
    best, bd = spawns[0], -1
    for s in spawns:
        d = min([math.hypot(s.x - p.x, s.z - p.z) for p in pilotes if p.vivant] or [999])
        if d > bd:
            best, bd = s, d
    return best


# ---- Déplacement au sol 3D (bots, zombies) : marches, toits, chute --------------------
def hauteur_sol(x, z, r, ymax):
    """Plus haute surface sous les pieds (<= ymax) : sol, marche, toit, dalle."""
    best = 0.0
    get = grille.get
    xm, xp, zm, zp = x - r, x + r, z - r, z + r
    for i in range(int(xm // CELL), int(xp // CELL) + 1):
        for j in range(int(zm // CELL), int(zp // CELL) + 1):
            cell = get((i, j))
            if cell:
                for b in cell:
                    y1 = b[5]
                    if best < y1 <= ymax and xp > b[0] and xm < b[1] and zp > b[2] and zm < b[3]:
                        best = y1
    return best


def marcher(e, dx, dz, v, dt):
    """Avance l'entité (monte les marches <= 0,5 m, tombe dans le vide). Retourne True si elle a bougé."""
    nx, nz = e.x + dx * v * dt, e.z + dz * v * dt
    ok = False
    if hits(nx, e.y + .5, e.z, e.r, e.h - .5) is None:
        e.x, ok = nx, True
    if hits(e.x, e.y + .5, nz, e.r, e.h - .5) is None:
        e.z, ok = nz, True
    sol = hauteur_sol(e.x, e.z, e.r, e.y + .55)
    if e.y > sol + .02:
        vy = getattr(e, 'vy', 0) + 22 * dt
        e.vy = vy
        e.y = max(sol, e.y - vy * dt)
    else:
        e.y, e.vy = sol, 0
    return ok and (abs(dx) + abs(dz)) > 0


def libre(a, b, hauteur=.9):
    """Chemin rectiligne dégagé (bâtiments) entre deux points, à hauteur de corps."""
    o = Vec3(a.x, a.y + hauteur, a.z)
    d = Vec3(b.x - a.x, 0, b.z - a.z)
    l = d.length()
    return l < .1 or ray_world(o, d * (1.0 / l), l) >= l - .3
