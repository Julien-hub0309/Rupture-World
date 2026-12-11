"""hud.py - Interface : réticule, barres PV/armure, munitions, chrono jour/nuit, scores,
messages, minimap (bâtiments, pilotes proches, zombies proches, Titan)."""
import math
from ursina import *
from partie import etat as E
import parametres.graphismes as G
from parametres import clavier as K

MM_TAILLE, MM_POS = .36, Vec2(-.70, -.14)


def _barre(x, y, w, h, col):
    fond = Entity(parent=camera.ui, model='quad', origin=(-.5, 0), position=(x, y), scale=(w, h),
                  color=Color(0, 0, 0, .55))
    rempl = Entity(parent=camera.ui, model='quad', origin=(-.5, 0), position=(x, y), scale=(w, h * .7),
                   color=col, z=-.01)
    return fond, rempl


class HUD(Entity):
    def __init__(self):
        super().__init__()
        self.nuit = Entity(parent=camera.ui, model='quad', scale=(4, 2), z=2, color=Color(0, 0, .06, 0))
        self.hurt = Entity(parent=camera.ui, model='quad', scale=(4, 2), z=2, color=Color(1, 0, 0, 0))
        # réticule en croix
        self.cross = Entity(parent=camera.ui)
        self.cross_parts = [Entity(parent=self.cross, model='quad', scale=sc, position=pos, color=color.white)
                            for sc, pos in (((.012, .0025), (-.012, 0)), ((.012, .0025), (.012, 0)),
                                            ((.0025, .012), (0, .012)), ((.0025, .012), (0, -.012)))]
        Entity(parent=self.cross, model='quad', scale=.003, color=color.white)
        # lunette de sniper : fenêtre ronde simulée par 4 masques + réticule fin
        self.scope = [Entity(parent=camera.ui, model='quad', color=color.black, z=1, enabled=False, scale=sc, position=pos)
                      for sc, pos in (((4, 1), (0, .85)), ((4, 1), (0, -.85)), ((2, 2), (-1.35, 0)), ((2, 2), (1.35, 0)))]
        self.scope += [Entity(parent=camera.ui, model='quad', color=color.black, z=.8, enabled=False, scale=(.9, .002)),
                       Entity(parent=camera.ui, model='quad', color=color.black, z=.8, enabled=False, scale=(.002, .9))]
        # textes
        self.t_timer = Text('', origin=(0, 0), position=(0, .46), scale=2)
        self.t_phase = Text('', origin=(0, 0), position=(0, .41), scale=1.1)
        self.t_score = Text('', position=(-.88, .47), scale=1.1)
        self.t_feed = Text('', origin=(.5, .5), position=(.88, .47), scale=1.0, color=color.yellow)
        self.t_titan = Text('', origin=(0, 0), position=(0, .35), scale=1.2, color=color.orange)
        self.t_hp = Text('', position=(-.86, -.405), scale=1.0, color=color.white)
        self.t_ammo = Text('', origin=(.5, .5), position=(.88, -.40), scale=2.2)
        self.t_arme = Text('', origin=(.5, .5), position=(.88, -.455), scale=1.0, color=color.light_gray)
        self.t_info = Text('', origin=(.5, .5), position=(.88, -.345), scale=1.0, color=color.light_gray)
        self.banner = Text('', origin=(0, 0), y=.27, scale=2.6, color=color.orange)
        self.t_mode = Text('', origin=(0, 0), position=(0, .315), scale=1.1, color=color.cyan)
        self.b_fond, self.b_zone = _barre(-.16, .275, .32, .02, color.lime)
        self.fleche = Entity(parent=camera.ui, model=Mesh(vertices=[(0, .5, 0), (.4, -.4, 0), (-.4, -.4, 0)], triangles=[(0, 1, 2)]),
                             scale=.03, position=(0, .225), color=color.cyan, enabled=False)
        self.pt_obj = Entity(parent=camera.ui, model='quad', scale=.016, z=-.05, color=color.cyan, enabled=False)
        self.t_etat = Text('', origin=(0, 0), y=.12, scale=2, color=color.white)
        # barres
        _, self.b_hp = _barre(-.86, -.44, .32, .026, color.lime)
        _, self.b_arm = _barre(-.86, -.468, .32, .012, color.azure)
        # minimap
        self.mm = Entity(parent=camera.ui, model='quad', position=MM_POS, scale=MM_TAILLE,
                         color=Color(0, 0, 0, .55))
        k = MM_TAILLE / (2 * E.DEMI_MAP)
        # OPTIMISATION : tous les bâtiments de la minimap = UN seul maillage (et non ~150 entités)
        V, T, C = [], [], []
        col = Color(.6, .65, .7, .6)
        for (x0, x1, z0, z1, y0, y1) in E.boxes:
            if (x1 - x0) > 14 and (z1 - z0) > 14 and y1 > 5 and x1 - x0 < 60 and y0 == 0:
                i = len(V)
                a, b, c, d = MM_POS.x + x0 * k, MM_POS.x + x1 * k, MM_POS.y + z0 * k, MM_POS.y + z1 * k
                V += [(a, c, -.01), (b, c, -.01), (b, d, -.01), (a, d, -.01)]
                C += [col] * 4
                T += [(i, i + 2, i + 1), (i, i + 3, i + 2)]
        if V:
            self.mm_bat = Entity(parent=camera.ui, model=Mesh(vertices=V, triangles=T, colors=C, static=True))
            self.mm_bat.setTwoSided(True)
        self.pts_pil = [Entity(parent=camera.ui, model='quad', scale=.011, z=-.03, enabled=False) for _ in range(6)]
        self.pts_zom = [Entity(parent=camera.ui, model='quad', scale=.006, z=-.02, color=color.lime, enabled=False)
                        for _ in range(40)]
        self.pt_titan = Entity(parent=camera.ui, model='quad', scale=.012, z=-.03, color=color.orange, enabled=False)
        self.pt_moi = Entity(parent=camera.ui, model='quad', scale=(.011, .02), z=-.04, color=color.white)
        Text('ZQSD bouger | Espace saut/grimper | Echap options (touches, souris, graphismes)',
             origin=(0, 0), y=-.485, scale=.7, color=color.gray)
        self.hurt_a, self.hitm, self.ban_t, self.acc = 0, 0, 0, 0
        self.feed = []

    # ---- évènements ------------------------------------------------------------
    def degats(self):
        self.hurt_a = .45

    def touche(self, tete=False):
        self.hitm = .12 if not tete else .25

    def msg(self, texte, ttl=5):
        self.feed = (self.feed + [[texte, ttl]])[-6:]

    def banniere(self, texte, duree=3):
        self.banner.text, self.ban_t = texte, duree

    # ---- boucle --------------------------------------------------------------------
    def update(self):
        dt = time.dt
        j = E.joueur
        bas = j is not None and j.vivant and j.hp < j.hp_max * .3 and j.mode == 'pilot'
        pulse = .18 + .12 * abs(math.sin(time.time() * 5)) if bas else 0
        self.hurt_a = max(0, self.hurt_a - dt * .8)
        self.hurt.color = Color(1, 0, 0, max(self.hurt_a, pulse))
        self.hitm -= dt
        for p in self.cross_parts:
            p.color = color.red if self.hitm > 0 else color.white
        visee = j is not None and j.zoom
        lunette = visee and getattr(j, 'lunette', False)
        self.cross.enabled = not visee
        for e in self.scope:
            e.enabled = lunette
        if self.ban_t > 0:
            self.ban_t -= dt
            if self.ban_t <= 0:
                self.banner.text = ''
        for m in self.feed:
            m[1] -= dt
        self.feed = [m for m in self.feed if m[1] > 0]
        self.acc += dt
        if self.acc < .1:
            return
        self.acc = 0
        self.rafraichir()

    @staticmethod
    def _t(t, v):
        """Change un texte seulement s'il a varié : régénérer un Text coûte cher (maillage de glyphes)."""
        if t.text != v:
            t.text = v

    def rafraichir(self):
        P, p = E.partie, E.joueur
        if P is None or p is None:
            return
        self._t(self.t_feed, '\n'.join(m[0] for m in self.feed))
        for e in [self.mm, self.pt_moi]:
            e.enabled = P.en_cours
        if not P.en_cours:
            for t in (self.t_timer, self.t_phase, self.t_score, self.t_titan, self.t_hp, self.t_ammo,
                      self.t_arme, self.t_info, self.t_etat, self.t_mode):
                self._t(t, '')
            for b in (self.b_hp, self.b_arm, self.b_zone, self.b_fond):
                b.scale_x = 0
            self.fleche.enabled = self.pt_obj.enabled = False
            return
        reste = P.temps_restant()
        self._t(self.t_timer, f'{int(reste // 60):02d}:{int(reste % 60):02d}')
        self._t(self.t_phase, P.phase_texte())
        self._t(self.t_score, P.lignes_score(p))
        self._t(self.t_mode, P.info_mode())

        if P.pause:
            etat = 'PAUSE'
        elif p.elimine and not P.fini:
            etat = 'ELIMINE - spectateur\n[R] relancer une partie'
        elif P.fini:
            etat = P.resultat + '\n[R] rejouer'
        elif not p.vivant:
            etat = f'MORT - reapparition... (-{E.COUT_RESPAWN} pts)'
        else:
            etat = ''
        self._t(self.t_etat, etat)

        # objectif du mode (zone / point de passage) : flèche + barre + point sur la minimap
        obj, barre = P.objectif(), P.barre()
        if obj is not None and not P.fini:
            ang = math.degrees(math.atan2(obj.x - p.x, obj.z - p.z)) - p.rotation_y
            self.fleche.enabled = True
            self.fleche.rotation_z = -ang
        else:
            self.fleche.enabled = False
        if barre is not None and not P.fini:
            self.b_fond.scale_x, self.b_zone.scale_x = .32, .32 * max(0, min(1, barre[0]))
            self.b_zone.color = barre[1]
        else:
            self.b_fond.scale_x = self.b_zone.scale_x = 0

        a = p.arme_active() if p.armes else None
        if p.mode == 'titan':
            self._t(self.t_titan, '[E] EJECTION   [V] EPEE')
            self._t(self.t_hp, f'TITAN {int(p.titan_hp)}')
            self.b_hp.scale_x = .32 * max(0, min(1, p.titan_hp / 400))
            self.b_hp.color = color.orange
            self.b_arm.scale_x = 0
        else:
            t = p.titan
            if t is None or not t.vivant:
                if p.titan_cd > 0:
                    txt = f'TITAN PRET DANS {int(p.titan_cd) + 1}s'
                elif p.score >= E.COUT_TITAN:
                    txt = f'[{K.slot_nom("titan", 0)}] APPELER LE TITAN (-{E.COUT_TITAN} pts)'
                else:
                    txt = f'TITAN : {E.COUT_TITAN} pts requis'
            elif t.state == 'falling':
                txt = 'TITANFALL EN COURS...'
            else:
                from bot.titan import ORDRES
                if distance(p.position, t.position) < 8:
                    txt = f'[{K.slot_nom("interagir", 0)}] EMBARQUER   -   ordre : {ORDRES[t.ordre]}'
                else:
                    txt = (f'TITAN : {ORDRES[t.ordre]}   [{K.slot_nom("ordre_suivre", 0)}] suivre  '
                           f'[{K.slot_nom("ordre_garder", 0)}] garder  [{K.slot_nom("ordre_aller", 0)}] aller  '
                           f'[{K.slot_nom("ordre_attaquer", 0)}] attaquer')
            self._t(self.t_titan, txt)
            fr = max(0, min(1, p.hp / max(1, p.hp_max)))
            self._t(self.t_hp, f'PV {int(p.hp)}   ARMURE {int(p.armure)}')
            self.b_hp.scale_x = .32 * fr
            self.b_hp.color = Color(1 - fr, .4 + .6 * fr, .1, 1)
            self.b_arm.scale_x = .32 * min(1, p.armure / 50)
        if a is not None:
            self._t(self.t_arme, a.nom)
            if a.melee:
                self._t(self.t_ammo, '')
            elif a.rech > 0:
                self._t(self.t_ammo, 'RECHARGE')
            elif a.reserve is None:
                self._t(self.t_ammo, f'{a.munitions} / INF')
            else:
                self._t(self.t_ammo, f'{a.munitions} / {a.reserve}')
        self._t(self.t_info, f'{p.nb_tactique}x {p.tactique}' if p.mode == 'pilot' and p.nb_tactique else '')
        self.maj_minimap(p, obj)

    def maj_minimap(self, p, obj=None):
        k = MM_TAILLE / (2 * E.DEMI_MAP)
        lim = MM_TAILLE / 2

        def pos(o):
            return (MM_POS.x + o.x * k, MM_POS.y + o.z * k)
        self.pt_moi.position = (*pos(p), -.04)
        self.pt_moi.rotation_z = -p.rotation_y
        self.pt_obj.enabled = obj is not None
        if obj is not None:
            self.pt_obj.position = (*pos(obj), -.05)
        autres = [q for q in E.pilotes if q is not p and q.vivant and not q.elimine
                  and math.hypot(q.x - p.x, q.z - p.z) < 80]
        for i, e in enumerate(self.pts_pil):
            e.enabled = i < len(autres)
            if e.enabled:
                e.position, e.color = (*pos(autres[i]), -.03), autres[i].couleur
        px, pz = p.x, p.z
        proches = [z for z in E.zombies if (z.x - px) ** 2 + (z.z - pz) ** 2 < 3600][:len(self.pts_zom)]
        for i, e in enumerate(self.pts_zom):
            e.enabled = i < len(proches)
            if e.enabled:
                e.position = (*pos(proches[i]), -.02)
                e.color = color.red if proches[i].geant else color.lime
        t = p.titan
        self.pt_titan.enabled = bool(t is not None and t.vivant and t.state == 'ready')
        if self.pt_titan.enabled:
            self.pt_titan.position = (*pos(t), -.03)
