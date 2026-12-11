"""Point d'entrée Void Punk Gwent."""

from __future__ import annotations
import random
from module.adversaire import Adversaire
from module.camps import Camps
from module.carte import Carte
from module.joueur import Joueur
from module.partie import Partie
from module.ui import Ui


def build_catalogue_cartes() -> dict[str, Carte]:
    ST_GARDE = {"PV": 100, "Mana": 50, "FOR": 6, "RES": 7, "INT": 4, "DEX": 5, "AGI": 3}
    ST_OFFICIER = {"PV": 80, "Mana": 70, "FOR": 6, "RES": 6, "INT": 6, "DEX": 6, "AGI": 6}
    ST_SORCIERE = {"PV": 70, "Mana": 80, "FOR": 4, "RES": 5, "INT": 7, "DEX": 7, "AGI": 7}
    ST_MONSTRE = {"PV": 150, "Mana": 0, "FOR": 7, "RES": 7, "INT": 2, "DEX": 3, "AGI": 3}
    ST_MOINE = {"PV": 115, "Mana": 20, "FOR": 7, "RES": 7, "INT": 5, "DEX": 4, "AGI": 4}
    ST_HARPONNEUR = {"PV": 100, "Mana": 100, "FOR": 7, "RES": 7, "INT": 7, "DEX": 7, "AGI": 7}

    return {
        "Capitaine Aldric": Carte(
            "Capitaine Aldric", classe_entite="Officier", biome="Villes",
            type_carte="heros", capacite="commandement_garde", rarete="Légendaire",
            stats_rpg={"PV": 110, "Mana": 90, "FOR": 7, "RES": 7, "INT": 8, "DEX": 7, "AGI": 7},
            faction="villes"
        ),
        "Sergent Varen": Carte(
            "Sergent Varen", classe_entite="Garde Urbain", biome="Villes",
            type_carte="heros", ligne="corps_a_corps", capacite="surcharge_thermique", rarete="Épique",
            stats_rpg={"PV": 130, "Mana": 60, "FOR": 8, "RES": 8, "INT": 5, "DEX": 6, "AGI": 4},
            faction="villes"
        ),
        "Lieutenant Cassian": Carte(
            "Lieutenant Cassian", classe_entite="Officier", biome="Villes",
            type_carte="unite", ligne="polyvalent", capacite="commandement_garde", rarete="Rare",
            stats_rpg=ST_OFFICIER, faction="villes"
        ),
        "Intendant Miroslav": Carte(
            "Intendant Miroslav", classe_entite="Officier", biome="Villes",
            type_carte="unite", ligne="distance", capacite="espion", rarete="Rare",
            stats_rpg=ST_OFFICIER, faction="villes"
        ),
        "Chancelier Vesper": Carte(
            "Chancelier Vesper", classe_entite="Officier", biome="Villes",
            type_carte="unite", ligne="siege", capacite="surcharge_thermique", rarete="Peu commune",
            stats_rpg=ST_OFFICIER, faction="villes"
        ),
        "Sentinelle de la Porte": Carte(
            "Sentinelle de la Porte", classe_entite="Garde Urbain", biome="Villes",
            type_carte="unite", ligne="corps_a_corps", capacite="lien", mot_cle="escouade_urbaine",
            rarete="Commune", stats_rpg=ST_GARDE, faction="villes"
        ),
        "Hallebardier de Ronde": Carte(
            "Hallebardier de Ronde", classe_entite="Garde Urbain", biome="Villes",
            type_carte="unite", ligne="corps_a_corps", capacite="lien", mot_cle="escouade_urbaine",
            rarete="Commune", stats_rpg=ST_GARDE, faction="villes"
        ),
        "Patrouilleur de Quartier": Carte(
            "Patrouilleur de Quartier", classe_entite="Garde Urbain", biome="Villes",
            type_carte="unite", ligne="corps_a_corps", capacite="lien", mot_cle="escouade_urbaine",
            rarete="Commune", stats_rpg=ST_GARDE, faction="villes"
        ),
        "Fondeur des Forges": Carte(
            "Fondeur des Forges", classe_entite="Garde Urbain", biome="Villes",
            type_carte="unite", ligne="siege", rarete="Peu commune", delta_temp=2,
            stats_rpg={"PV": 110, "Mana": 30, "FOR": 7, "RES": 8, "INT": 4, "DEX": 5, "AGI": 3},
            faction="villes"
        ),
        "Baliste des Remparts": Carte(
            "Baliste des Remparts", classe_entite="Garde Urbain", biome="Villes",
            type_carte="unite", ligne="siege", rarete="Peu commune",
            stats_rpg={"PV": 90, "Mana": 0, "FOR": 8, "RES": 6, "INT": 4, "DEX": 7, "AGI": 2},
            faction="villes"
        ),
        "Archisorciere Morwenna": Carte(
            "Archisorciere Morwenna", classe_entite="Sorcière", biome="Forêts",
            type_carte="heros", capacite="brulure", rarete="Légendaire",
            stats_rpg={"PV": 95, "Mana": 120, "FOR": 5, "RES": 6, "INT": 10, "DEX": 8, "AGI": 8},
            faction="forets"
        ),
        "Sylphide des Ronces": Carte(
            "Sylphide des Ronces", classe_entite="Sorcière", biome="Forêts",
            type_carte="unite", ligne="distance", capacite="rassemblement", mot_cle="coven_sylvestre",
            rarete="Peu commune", stats_rpg=ST_SORCIERE, faction="forets"
        ),
        "Tisse-Brume de Sylve": Carte(
            "Tisse-Brume de Sylve", classe_entite="Sorcière", biome="Forêts",
            type_carte="unite", ligne="distance", capacite="rassemblement", mot_cle="coven_sylvestre",
            rarete="Peu commune", stats_rpg=ST_SORCIERE, faction="forets"
        ),
        "Haruspice des Bois": Carte(
            "Haruspice des Bois", classe_entite="Sorcière", biome="Forêts",
            type_carte="unite", ligne="distance", capacite="soin_braises", rarete="Rare",
            stats_rpg=ST_SORCIERE, faction="forets"
        ),
        "Chamane des Racines": Carte(
            "Chamane des Racines", classe_entite="Sorcière", biome="Forêts",
            type_carte="unite", ligne="polyvalent", capacite="brulure", rarete="Très rare",
            stats_rpg={"PV": 85, "Mana": 100, "FOR": 5, "RES": 6, "INT": 9, "DEX": 7, "AGI": 7},
            faction="forets"
        ),
        "Loup-Garou Alpha": Carte(
            "Loup-Garou Alpha", classe_entite="Monstre", biome="Forêts",
            type_carte="heros", ligne="corps_a_corps", capacite="rassemblement", mot_cle="meute_foret",
            rarete="Épique", stats_rpg={"PV": 180, "Mana": 0, "FOR": 9, "RES": 8, "INT": 3, "DEX": 5, "AGI": 5},
            faction="forets"
        ),
        "Traqueur des Fourres": Carte(
            "Traqueur des Fourres", classe_entite="Monstre", biome="Forêts",
            type_carte="unite", ligne="corps_a_corps", capacite="rassemblement", mot_cle="meute_foret",
            rarete="Commune", stats_rpg=ST_MONSTRE, faction="forets"
        ),
        "Goule Sylvestre": Carte(
            "Goule Sylvestre", classe_entite="Monstre", biome="Forêts",
            type_carte="unite", ligne="corps_a_corps", capacite="rassemblement", mot_cle="meute_foret",
            rarete="Commune", stats_rpg=ST_MONSTRE, faction="forets"
        ),
        "Rodeur Mousseux": Carte(
            "Rodeur Mousseux", classe_entite="Monstre", biome="Forêts",
            type_carte="unite", ligne="corps_a_corps", capacite="rassemblement", mot_cle="meute_foret",
            rarete="Commune", stats_rpg=ST_MONSTRE, faction="forets"
        ),
        "Bete d'Ecorce": Carte(
            "Bete d'Ecorce", classe_entite="Monstre", biome="Forêts",
            type_carte="unite", ligne="siege", rarete="Peu commune",
            stats_rpg={"PV": 170, "Mana": 0, "FOR": 8, "RES": 9, "INT": 2, "DEX": 2, "AGI": 2},
            faction="forets"
        ),
        "Pere Theodoric": Carte(
            "Pere Theodoric", classe_entite="Moine", biome="Donjons",
            type_carte="heros", capacite="soin_braises", rarete="Légendaire",
            stats_rpg={"PV": 140, "Mana": 50, "FOR": 8, "RES": 9, "INT": 7, "DEX": 5, "AGI": 5},
            faction="donjons"
        ),
        "Maitre-Harponneur Korin": Carte(
            "Maitre-Harponneur Korin", classe_entite="Harponneur", biome="Donjons",
            type_carte="heros", ligne="siege", capacite="brulure", rarete="Épique",
            stats_rpg={"PV": 120, "Mana": 120, "FOR": 8, "RES": 8, "INT": 8, "DEX": 9, "AGI": 8},
            faction="donjons"
        ),
        "Frere Penitent": Carte(
            "Frere Penitent", classe_entite="Moine", biome="Donjons",
            type_carte="unite", ligne="corps_a_corps", capacite="lien", mot_cle="duo_monastique",
            rarete="Commune", stats_rpg=ST_MOINE, faction="donjons"
        ),
        "Gardien du Reliquaire": Carte(
            "Gardien du Reliquaire", classe_entite="Moine", biome="Donjons",
            type_carte="unite", ligne="corps_a_corps", capacite="lien", mot_cle="duo_monastique",
            rarete="Peu commune", stats_rpg=ST_MOINE, faction="donjons"
        ),
        "Inquisiteur des Cryptes": Carte(
            "Inquisiteur des Cryptes", classe_entite="Moine", biome="Donjons",
            type_carte="unite", ligne="corps_a_corps", capacite="soin_braises", rarete="Rare",
            stats_rpg=ST_MOINE, faction="donjons"
        ),
        "Chasseur des Abysses": Carte(
            "Chasseur des Abysses", classe_entite="Harponneur", biome="Donjons",
            type_carte="unite", ligne="siege", capacite="lien", mot_cle="duo_harpon",
            rarete="Peu commune", stats_rpg=ST_HARPONNEUR, faction="donjons"
        ),
        "Traqueur des Profondeurs": Carte(
            "Traqueur des Profondeurs", classe_entite="Harponneur", biome="Donjons",
            type_carte="unite", ligne="distance", capacite="lien", mot_cle="duo_harpon",
            rarete="Rare", stats_rpg=ST_HARPONNEUR, faction="donjons"
        ),
        "Lance-Grappin des Caverns": Carte(
            "Lance-Grappin des Caverns", classe_entite="Harponneur", biome="Donjons",
            type_carte="unite", ligne="polyvalent", capacite="espion", rarete="Très rare",
            stats_rpg=ST_HARPONNEUR, faction="donjons"
        ),
        "Prisme du Void": Carte(
            "Prisme du Void", classe_entite="Relique du Void", biome="Le Void",
            type_carte="relique", ligne="distance", capacite="relique_void", rarete="Très rare",
            stats_rpg={"PV": 90, "Mana": 110, "FOR": 6, "RES": 6, "INT": 9, "DEX": 7, "AGI": 7},
            faction="void"
        ),
        "Cœur de Braise Vivante": Carte(
            "Cœur de Braise Vivante", classe_entite="Relique du Cœur", biome="Le Void",
            type_carte="relique", ligne="corps_a_corps", capacite="surcharge_thermique", rarete="Épique",
            stats_rpg={"PV": 120, "Mana": 90, "FOR": 7, "RES": 8, "INT": 8, "DEX": 6, "AGI": 5},
            faction="void"
        ),
        "Ancre des Abysses": Carte(
            "Ancre des Abysses", classe_entite="Relique du Void", biome="Le Void",
            type_carte="relique", ligne="siege", capacite="brulure", rarete="Légendaire",
            stats_rpg={"PV": 135, "Mana": 80, "FOR": 8, "RES": 9, "INT": 7, "DEX": 7, "AGI": 5},
            faction="void"
        ),
        "Brouillard des Sous-Bois": Carte(
            "Brouillard des Sous-Bois", classe_entite="Sort de Biome", biome="Forêts",
            type_carte="meteo", ligne="distance", rarete="Commune"
        ),
        "Givre des Oubliettes": Carte(
            "Givre des Oubliettes", classe_entite="Sort de Biome", biome="Donjons",
            type_carte="meteo", ligne="corps_a_corps", rarete="Peu commune", delta_temp=-4
        ),
        "Deluge Urbain": Carte(
            "Deluge Urbain", classe_entite="Sort de Biome", biome="Villes",
            type_carte="meteo", ligne="siege", rarete="Commune"
        ),
        "Aube du Cœur": Carte(
            "Aube du Cœur", classe_entite="Sort de Biome", biome="Universel",
            type_carte="temps_clair", rarete="Peu commune", delta_temp=3
        ),
        "Cor de Ralliement": Carte(
            "Cor de Ralliement", classe_entite="Tactique", biome="Universel",
            type_carte="cor", ligne="polyvalent", rarete="Rare"
        ),
    }


def create_camp_villes(cat: dict[str, Carte]) -> Camps:
    deck = [
        cat["Sergent Varen"],
        cat["Lieutenant Cassian"],
        cat["Lieutenant Cassian"],
        cat["Intendant Miroslav"],
        cat["Chancelier Vesper"],
        cat["Sentinelle de la Porte"],
        cat["Hallebardier de Ronde"],
        cat["Patrouilleur de Quartier"],
        cat["Fondeur des Forges"],
        cat["Baliste des Remparts"],
        cat["Cœur de Braise Vivante"],
        cat["Cor de Ralliement"],
        cat["Deluge Urbain"],
        cat["Aube du Cœur"],
    ]
    return Camps(
        nom="Villes",
        bonus_faction="Escouades de Gardes & Officiers",
        decks_disponibles=[deck],
        heros_disponibles=[cat["Capitaine Aldric"]],
    )


def create_camp_forets(cat: dict[str, Carte]) -> Camps:
    deck = [
        cat["Loup-Garou Alpha"],
        cat["Sylphide des Ronces"],
        cat["Tisse-Brume de Sylve"],
        cat["Haruspice des Bois"],
        cat["Chamane des Racines"],
        cat["Traqueur des Fourres"],
        cat["Goule Sylvestre"],
        cat["Rodeur Mousseux"],
        cat["Bete d'Ecorce"],
        cat["Prisme du Void"],
        cat["Brouillard des Sous-Bois"],
        cat["Cor de Ralliement"],
        cat["Aube du Cœur"],
    ]
    return Camps(
        nom="Forêts",
        bonus_faction="Meute de Monstres & Coven de Sorcières",
        decks_disponibles=[deck],
        heros_disponibles=[cat["Archisorciere Morwenna"]],
    )


def create_camp_donjons(cat: dict[str, Carte]) -> Camps:
    deck = [
        cat["Maitre-Harponneur Korin"],
        cat["Frere Penitent"],
        cat["Gardien du Reliquaire"],
        cat["Inquisiteur des Cryptes"],
        cat["Chasseur des Abysses"],
        cat["Traqueur des Profondeurs"],
        cat["Lance-Grappin des Caverns"],
        cat["Ancre des Abysses"],
        cat["Givre des Oubliettes"],
        cat["Cor de Ralliement"],
        cat["Aube du Cœur"],
    ]
    return Camps(
        nom="Donjons",
        bonus_faction="Duos de Moines & Harponneurs",
        decks_disponibles=[deck],
        heros_disponibles=[cat["Pere Theodoric"]],
    )


def _construire_partie(camp_joueur: Camps, camp_adversaire: Camps) -> Partie:
    deck_j = camp_joueur.choisir_deck().copy()
    deck_a = camp_adversaire.choisir_deck().copy()
    random.shuffle(deck_j)
    random.shuffle(deck_a)

    joueur = Joueur(
        nom="Joueur",
        camp=camp_joueur,
        chef=camp_joueur.choisir_heros(),
        main=deck_j[:7],
        deck=deck_j[7:],
    )
    adversaire = Adversaire(
        nom="Adversaire",
        camp=camp_adversaire,
        chef=camp_adversaire.choisir_heros(),
        main=deck_a[:7],
        deck=deck_a[7:],
    )

    partie = Partie(joueur, adversaire, temperature=14, niveau_coeur=2)
    partie.preparer_manche()
    return partie


def main() -> None:
    cat = build_catalogue_cartes()
    camp_villes = create_camp_villes(cat)
    camp_forets = create_camp_forets(cat)
    camp_donjons = create_camp_donjons(cat)
    factions = [camp_villes, camp_forets, camp_donjons]

    partie_initiale = _construire_partie(camp_villes, camp_forets)
    ui_holder: dict[str, Ui] = {}

    def demarrer_avec_faction(camp_choisi: Camps) -> None:
        adversaires_possibles = [c for c in factions if c.nom != camp_choisi.nom]
        camp_ia = random.choice(adversaires_possibles)
        nouvelle_partie = _construire_partie(camp_choisi, camp_ia)
        ui_holder["ui"].partie = nouvelle_partie

    ui = Ui(
        partie_initiale,
        factions_disponibles=factions,
        on_demarrer_faction=demarrer_avec_faction,
    )
    ui_holder["ui"] = ui
    ui.run()


if __name__ == "__main__":
    main()