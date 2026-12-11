from partie import etat as E
from .craft_commun import donnees, reset
from . import craft_amelioration, craft_classe, craft_augmentation
from . import craft_grenade, craft_armure, craft_soin


def on_loot(p, type_loot):
    """True = loot pris, False = refusé (stock plein), None = pas géré ici (munitions)."""
    if type_loot == 'arme':                          # ROUGE
        d = donnees(p)
        d['rouge'] += 1
        n = d['rouge']
        craft_amelioration.verifier(p, n)            # 3
        craft_classe.verifier(p, n)                  # 5
        craft_augmentation.verifier(p, n)            # 10 (après la classe)
        return True
    if type_loot == 'grenade':                       # ORANGE
        return craft_grenade.craft(p)
    if type_loot == 'armure':                        # BLEU
        return craft_armure.craft(p)
    if type_loot == 'soin':                          # VERT
        return craft_soin.craft(p)
    return None


def touche(key, p):
    """À appeler dans l'input() du joueur : craft.touche(key, E.joueur)."""
    if p is None or not getattr(getattr(E, 'partie', None), 'actif', True):
        return False
    if getattr(getattr(E, 'options', None), 'ouvert', False):
        return False
    from parametres import clavier as K
    if K.est(key, 'soin'):
        return craft_soin.utiliser(p)
    if K.est(key, 'armure'):
        return craft_armure.utiliser(p)
    return False


def auto(p):
    """Pilotes IA : utilisent leurs kits tout seuls (appelé ~10 fois/s depuis loot.ramassage)."""
    if p is getattr(E, 'joueur', None) or not hasattr(p, 'craft') or not p.vivant:
        return
    if p.hp < p.hp_max * .5:
        craft_soin.utiliser(p)
    elif getattr(p, 'armure', 0) <= 0:
        craft_armure.utiliser(p)