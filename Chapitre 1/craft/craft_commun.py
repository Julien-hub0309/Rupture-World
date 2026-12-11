"""craft_commun.py - État de craft de chaque pilote + utilitaires partagés."""
import importlib
from partie import etat as E


def defaut():
    return {'rouge': 0, 'orange': 0, 'bleu': 0, 'vert': 0, 'kits_soin': 0, 'kits_armure': 0,
            'niveau_melee': 0, 'arme_classe': False, 'augmentation': False}


def donnees(p):
    if not hasattr(p, 'craft'):
        p.craft = defaut()
    return p.craft


def reset(p):
    """À appeler quand une classe est (ré)appliquée : nouvelle partie / réapparition."""
    p.craft = defaut()
    p.mult_melee = 1


def message(p, texte):
    """Message à l'écran pour le joueur uniquement (E.msg)."""
    if p is not getattr(E, 'joueur', None):
        return
    try:
        E.msg(texte)
    except Exception:
        print(texte)


def nom_classe(p):
    c = getattr(p, 'classe', None)
    return c.get('nom') if isinstance(c, dict) else getattr(c, 'nom', None)


def uniques(armes):
    """Armes sans doublons (le slot 2 est le même couteau que le slot 1 au départ)."""
    vus, res = set(), []
    for a in armes or []:
        if a is not None and id(a) not in vus:
            vus.add(id(a))
            res.append(a)
    return res


def donner_arme(p, module):
    """Crée l'arme armes/<module>.py (creer()) et la met dans le slot 2 (le slot 1 reste le couteau).
    Le pilote (joueur ou IA) passe directement dessus."""
    try:
        arme = importlib.import_module(f'armes.{module}').creer()
    except (ImportError, AttributeError) as e:
        message(p, f"Arme « {module} » introuvable ({e})")
        return None
    armes = list(getattr(p, 'armes', None) or [])
    if len(armes) < 2:
        armes.append(arme)
    else:
        armes[1] = arme
    p.armes = armes
    if getattr(p, 'idx', 0) == 1:
        p.sur_changement_arme()                 # même slot, nouvel objet arme
    else:
        p.choisir_arme(1)                       # appelle sur_changement_arme()
    return arme


def arme_de_classe(p):
    armes = getattr(p, 'armes', None) or []
    return armes[1] if len(armes) > 1 and craft_ok(p) else None


def craft_ok(p):
    return donnees(p)['arme_classe']