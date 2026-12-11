"""Modèle de carte pour le jeu de cartes Void Punk."""

from __future__ import annotations


RARETES = (
    "Commune",
    "Peu commune",
    "Rare",
    "Très rare",
    "Épique",
    "Légendaire",
)

DESCRIPTIONS_EFFETS = {
    "espion": "Espion : posée chez l'adversaire, fait piocher 2 cartes.",
    "commandement_garde": "Commandement : renforce de +2 les Gardes et Officiers alliés de la ligne.",
    "surcharge_thermique": "Surcharge : élève la température (+4°C) et ajoute +1 aux alliés non immunisés.",
    "relique_void": "Relique du Void : abaisse la température (-3°C), gagne +3 et pioche 1 carte.",
    "soin_braises": "Braises : restaure la force de base des alliés blessés et rappelle une unité de la défausse.",
    "rassemblement": "Rassemblement : appelle depuis la main ou le deck les alliés partageant le même mot-clé.",
    "brulure": "Brûlure : détruit la ou les unités non immunisées ayant la plus grande force sur le plateau.",
    "lien": "Lien : multiplie la force si plusieurs cartes liées sont présentes sur la même ligne.",
}


class Carte:
    """Représente une unité, un héros, un sort de biome, une relique ou une tactique."""

    def __init__(
        self,
        nom: str,
        classe_entite: str = "Neutre",
        biome: str = "Universel",
        type_carte: str = "unite",
        ligne: str | None = None,
        capacite: str | None = None,
        stats_rpg: dict | None = None,
        force_base: int | None = None,
        est_immunisee: bool = False,
        faction: str = "neutre",
        mot_cle: str | None = None,
        rarete: str = "Commune",
        delta_temp: int = 0,
        texte_effet: str = "",
    ) -> None:
        self.nom = nom
        self.classe_entite = classe_entite
        self.biome = biome
        self.type_carte = type_carte
        self.ligne = ligne
        self.capacite = capacite
        self.est_immunisee = est_immunisee or (type_carte == "heros")
        self.faction = faction
        self.mot_cle = mot_cle
        self.rarete = rarete if rarete in RARETES else "Commune"
        self.delta_temp = delta_temp

        self.stats_rpg = {
            "PV": 100,
            "Mana": 0,
            "FOR": 5,
            "RES": 5,
            "INT": 5,
            "DEX": 5,
            "AGI": 5,
        }
        if stats_rpg:
            self.stats_rpg.update(stats_rpg)

        if force_base is not None:
            self.force_base = force_base
        elif type_carte in ("meteo", "cor", "temps_clair"):
            self.force_base = 0
        else:
            s = self.stats_rpg
            self.force_base = max(
                1,
                round((s["PV"] / 25) + s["FOR"] + (s["INT"] * 0.4) + (s["DEX"] * 0.3)),
            )

        self.force_actuelle = self.force_base
        self.texte_effet = texte_effet or self._generer_description_rapide()

    def _generer_description_rapide(self) -> str:
        if self.type_carte == "heros" and self.ligne is None:
            base = "Chef d'armée : pouvoir activable une fois par partie."
        elif self.type_carte == "meteo":
            base = f"Altération de biome : réduit la force des unités non immunisées de {self.ligne or 'la ligne'} à 1."
        elif self.type_carte == "cor":
            base = "Cor tactique : double la force des unités non immunisées de la ligne choisie."
        elif self.type_carte == "temps_clair":
            base = "Temps clair : dissipe toutes les altérations de biome actives."
        else:
            base = f"Déploie {self.force_base} pt(s) de force"
            if self.ligne and self.ligne != "polyvalent":
                base += f" en {self.ligne.replace('_', ' ')}."
            elif self.ligne == "polyvalent":
                base += " en mêlée ou à distance."
            else:
                base += "."

        if self.capacite and self.capacite in DESCRIPTIONS_EFFETS:
            return f"{base} {DESCRIPTIONS_EFFETS[self.capacite]}"
        return base

    def reset_force(self) -> None:
        self.force_actuelle = self.force_base

    def jouer(self, joueur, plateau, adversaire=None, ligne_choisie=None, partie=None) -> str:
        ligne_cible = ligne_choisie or self.ligne

        if partie is not None and self.delta_temp != 0:
            partie.ajuster_temperature(self.delta_temp)

        if self.type_carte == "heros" and self.ligne is None:
            joueur.chef = self
            return f"{joueur.nom} désigne {self.nom} ({self.classe_entite}) comme chef."

        if self.type_carte == "temps_clair":
            for l in plateau.LIGNES:
                plateau.meteos_actives[l] = None
            if partie is not None:
                partie.temperature = max(partie.temperature, 12)
            return f"{joueur.nom} lance {self.nom} : les effets de ligne sont dissipés."

        if self.type_carte == "meteo":
            if ligne_cible in plateau.LIGNES:
                plateau.meteos_actives[ligne_cible] = self.nom
                return f"{joueur.nom} joue {self.nom} sur {ligne_cible}."
            return f"{joueur.nom} joue {self.nom}."

        if self.type_carte == "cor":
            if ligne_cible in plateau.LIGNES:
                plateau.cors_actifs[ligne_cible] = True
                return f"{joueur.nom} joue {self.nom} sur {ligne_cible} (force x2)."
            return f"{joueur.nom} joue {self.nom}."

        if self.type_carte in ("unite", "heros", "relique"):
            est_espion = self.capacite == "espion"
            cible_joueur = adversaire if (est_espion and adversaire is not None) else joueur
            ligne_finale = ligne_cible if ligne_cible in plateau.LIGNES else "corps_a_corps"

            plateau.ajouter_carte(self, cible_joueur, ligne_override=ligne_finale)
            msg_effet = self.utiliser_effet(joueur, plateau, adversaire, ligne_finale, partie=partie)
            base_msg = f"{joueur.nom} joue {self.nom} ({self.force_actuelle} pts) en {ligne_finale}."
            return f"{base_msg} {msg_effet}".strip()

        return f"{joueur.nom} joue {self.nom}."

    def utiliser_effet(self, joueur, plateau, adversaire=None, ligne_posee=None, partie=None) -> str:
        messages: list[str] = []

        if self.capacite == "espion":
            piochees = []
            for _ in range(2):
                if joueur.deck:
                    c = joueur.deck.pop(0)
                    joueur.main.append(c)
                    piochees.append(c.nom)
            if piochees:
                messages.append(f"Pioche +{len(piochees)} ({', '.join(piochees)}).")

        elif self.capacite == "commandement_garde":
            boostes = 0
            for carte in plateau.get_lignes(joueur).get(ligne_posee or "corps_a_corps", []):
                if carte is not self and not carte.est_immunisee and carte.classe_entite in ("Garde Urbain", "Officier"):
                    carte.force_actuelle += 2
                    boostes += 1
            if boostes:
                messages.append(f"+2 force à {boostes} allié(s).")

        elif self.capacite == "surcharge_thermique":
            if partie is not None:
                partie.ajuster_temperature(4)
            boostes = 0
            for l in plateau.LIGNES:
                for carte in plateau.get_lignes(joueur).get(l, []):
                    if carte is not self and not carte.est_immunisee:
                        carte.force_actuelle += 1
                        boostes += 1
            messages.append(f"+4°C, +1 force à {boostes} allié(s).")

        elif self.capacite == "relique_void":
            if partie is not None:
                partie.ajuster_temperature(-3)
            self.force_actuelle += 3
            if joueur.deck:
                c = joueur.deck.pop(0)
                joueur.main.append(c)
                messages.append(f"-3°C, +3 force et pioche {c.nom}.")
            else:
                messages.append("-3°C et +3 force.")

        elif self.capacite == "soin_braises":
            soignes = 0
            for l in plateau.LIGNES:
                for carte in plateau.get_lignes(joueur).get(l, []):
                    if not carte.est_immunisee and carte.force_actuelle < carte.force_base:
                        carte.force_actuelle = carte.force_base
                        soignes += 1
            if soignes:
                messages.append(f"{soignes} allié(s) restauré(s).")
            unites_def = [c for c in joueur.defausse if c.type_carte == "unite" and not c.est_immunisee]
            if unites_def:
                c = max(unites_def, key=lambda x: x.force_base)
                joueur.defausse.remove(c)
                c.reset_force()
                ligne_c = c.ligne if c.ligne in plateau.LIGNES else "corps_a_corps"
                plateau.ajouter_carte(c, joueur, ligne_override=ligne_c)
                messages.append(f"Rappel : {c.nom}.")

        elif self.capacite == "rassemblement" and self.mot_cle:
            invocations = []
            for liste in (joueur.deck, joueur.main):
                for carte in list(liste):
                    if carte is not self and carte.mot_cle == self.mot_cle:
                        liste.remove(carte)
                        ligne_inv = carte.ligne if carte.ligne in plateau.LIGNES else (ligne_posee or "corps_a_corps")
                        plateau.ajouter_carte(carte, joueur, ligne_override=ligne_inv)
                        invocations.append(carte.nom)
            if invocations:
                messages.append(f"Rassemblement : {', '.join(invocations)}.")

        elif self.capacite == "brulure":
            cibles = []
            for l in plateau.LIGNES:
                for carte in plateau.lignes_joueur[l] + plateau.lignes_adversaire[l]:
                    if not carte.est_immunisee and carte is not self:
                        cibles.append((carte.force_actuelle, carte, l))
            if cibles:
                force_max = max(f for f, _, _ in cibles)
                detruites = []
                for f, carte, l in cibles:
                    if f == force_max:
                        if carte in plateau.lignes_joueur[l]:
                            plateau.lignes_joueur[l].remove(carte)
                        if carte in plateau.lignes_adversaire[l]:
                            plateau.lignes_adversaire[l].remove(carte)
                        if adversaire and carte not in adversaire.defausse:
                            adversaire.defausse.append(carte)
                        detruites.append(carte.nom)
                if detruites:
                    messages.append(f"Brûlure détruit : {', '.join(detruites)}.")

        return " ".join(messages)

    def __str__(self) -> str:
        return f"{self.nom} [{self.force_actuelle}]"