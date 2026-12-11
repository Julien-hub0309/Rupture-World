"""craft_classe.py - Loot ROUGE x5 : on obtient l'arme à feu de sa classe (slot 2)."""
from .craft_commun import donnees, message, donner_arme, nom_classe

PALIER = 5

# classe (champ "nom" de classe_X.py) -> module d'armes/ qui expose creer()
ARMES_CLASSE = {
    "ASSAUT": "fusil",
    "TACTIC": "smg",
    "SNIPER": "sniper",
    "BRECHE": "shotgun",
}
ARME_DEFAUT = "fusil"


def arme_de(p):
    return ARMES_CLASSE.get(str(nom_classe(p)).upper(), ARME_DEFAUT)


def verifier(p, n_rouge):
    d = donnees(p)
    if n_rouge < PALIER or d['arme_classe']:
        return False
    arme = donner_arme(p, arme_de(p))
    if arme is None:                      # échec : on réessaiera au prochain loot rouge
        return False
    d['arme_classe'] = True
    message(p, f"Arme de classe débloquée : {getattr(arme, 'nom', arme_de(p))}")
    return True