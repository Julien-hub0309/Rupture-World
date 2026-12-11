"""Moteur principal du jeu de gestion Void Punk."""

from __future__ import annotations
from dataclasses import dataclass
import random
from module.resources import (
    Building,
    LootGenerator,
    Player,
    Resource,
    Shop,
    build_consumable_catalog,
    build_initial_buildings,
)
from module.unite import Guard, Harpooner, Monk, Officer, Sorcerer, Unit

TASKS: list[str] = [
    "Récolter Charbon",
    "Récolter Bois",
    "Récolter Acier",
    "Chasser / Nourriture",
    "Soigner / Repos",
    "Garder / Chauffer",
]

RECRUIT_CLASSES = [
    ("Harponneur", Harpooner),
    ("Garde Urbain", Guard),
    ("Officier", Officer),
    ("Sorcière", Sorcerer),
    ("Moine", Monk),
]


@dataclass
class Law:
    """Directive / Loi à fort impact."""

    key: str
    title: str
    description: str
    espoir_delta: int
    malcontent_delta: int
    production_mult: float = 1.0
    food_need_mult: float = 1.0
    heating_cost_mult: float = 1.0
    pv_drain_per_worker: int = 0


LAWS_POOL: list[Law] = [
    Law(
        key="rations_reduites",
        title="Rations Réduites",
        description="Consommation de nourriture -35 %, mais Mécontentement +12 % et Espoir -6 %.",
        espoir_delta=-6,
        malcontent_delta=12,
        food_need_mult=0.65,
    ),
    Law(
        key="horaires_lourds",
        title="Horaires Lourds",
        description="Production +35 %, mais chaque travailleur perd 6 PV et Mécontentement +14 %.",
        espoir_delta=-5,
        malcontent_delta=14,
        production_mult=1.35,
        pv_drain_per_worker=6,
    ),
    Law(
        key="surcharge_thermique",
        title="Surcharge Thermique",
        description="Chauffage 25 % moins coûteux en Charbon, mais Espoir +8 % et risque de surcharge (+8 % Mécontentement).",
        espoir_delta=8,
        malcontent_delta=8,
        heating_cost_mult=0.75,
    ),
    Law(
        key="treve_solidaire",
        title="Trêve Solidaire",
        description="Espoir +12 % et Mécontentement -10 %, mais production -15 %.",
        espoir_delta=12,
        malcontent_delta=-10,
        production_mult=0.85,
    ),
]


class Game:
    """Orchestre l'état du campement, le temps, les bâtiments, les lois et les événements."""

    def __init__(self, days: int = 15, display=None) -> None:
        self.days: int = days
        self.day: int = 1
        self.temperature: int = 14
        self.heating_level: int = 2
        self.max_heating_level: int = 3
        self.espoir: int = 50
        self.malcontentment: int = 20
        self.prosperity: int = 50
        self.upgrades_count: int = 0

        # Système de temps : 0 = Pause, 1 = Temps normal, 3 = Avance rapide
        self.time_speed: int = 1
        self.day_progress: float = 0.0
        self._pending_event: str | None = None

        self.units: list[Unit] = [
            Guard(),
            Officer(),
            Sorcerer(),
            Monk(),
            Harpooner(),
        ]
        self.buildings: dict[str, Building] = build_initial_buildings()
        self.resources: dict[str, Resource] = {
            "Charbon": Resource("Charbon", amount=45, base_price=6),
            "Bois": Resource("Bois", amount=40, base_price=7),
            "Acier": Resource("Acier", amount=25, base_price=12),
            "Nourriture": Resource("Nourriture", amount=45, base_price=5),
            "Mana": Resource("Mana", amount=25, base_price=10),
        }

        self.catalog = build_consumable_catalog()
        self.loot_gen = LootGenerator()
        self.player = Player(money=150)
        self.shop = Shop(self.catalog)
        self.active_laws: list[Law] = []
        self.display = display
        self.logs: list[str] = []

    def log(self, message: str) -> None:
        self.logs.append(message)
        print(f"  -> {message}")

    def clamp_gauges(self) -> None:
        self.espoir = max(0, min(100, self.espoir))
        self.malcontentment = max(0, min(100, self.malcontentment))
        self.prosperity = max(0, min(100, self.prosperity))

    def is_game_over(self) -> tuple[bool, str]:
        if self.espoir <= 0:
            return True, "Défaite : L'Espoir du campement est tombé à 0 %."
        if self.malcontentment >= 100:
            return True, "Défaite : Le Mécontentement a atteint 100 % (révolte)."
        alive_units = [u for u in self.units if u.is_alive]
        if not alive_units:
            return True, "Défaite : Tous les membres du campement sont hors d'état de nuire."
        return False, ""

    def set_time_speed(self, speed: int) -> bool:
        """Définit la vitesse du temps : 0 (Pause), 1 (Normal), 3 (Avance rapide)."""
        if speed in (0, 1, 3):
            self.time_speed = speed
            return True
        return False

    def advance_time(self, dt_seconds: float) -> bool:
        """Fait avancer la progression de la journée. Retourne True à 100 %."""
        if self.time_speed <= 0 or dt_seconds <= 0:
            return False
        # En 1x : ~12 secondes par jour | En 3x : ~4 secondes par jour
        rate_per_second = 8.3333 * self.time_speed
        self.day_progress = min(100.0, self.day_progress + dt_seconds * rate_per_second)
        return self.day_progress >= 100.0

    def reset_day_progress(self) -> None:
        self.day_progress = 0.0

    def set_heating_level(self, level: int) -> bool:
        if 0 <= level <= self.max_heating_level:
            self.heating_level = level
            return True
        return False

    def assign_task(self, unit_index: int, task: str) -> bool:
        if 0 <= unit_index < len(self.units) and task in TASKS:
            unit = self.units[unit_index]
            if not unit.is_alive and task != "Soigner / Repos":
                return False
            unit.assigned_task = task
            return True
        return False

    def get_arrival_chance(self) -> float:
        """Calcule la probabilité (0.10 à 0.95) qu'un nouvel arrivant se présente."""
        base_chance = 0.20
        building_bonus = sum(b.get_arrival_bonus() for b in self.buildings.values() if b.owned)
        upgrade_bonus = self.upgrades_count * 0.04
        hope_factor = (self.espoir - 50) * 0.002
        total = base_chance + building_bonus + upgrade_bonus + hope_factor
        return round(max(0.10, min(0.95, total)), 3)

    def can_afford(self, money_cost: int, res_cost: dict[str, int]) -> bool:
        if not self.player.has_money(money_cost):
            return False
        for r_name, amt in res_cost.items():
            if r_name not in self.resources or self.resources[r_name].amount < amt:
                return False
        return True

    def pay_costs(self, money_cost: int, res_cost: dict[str, int]) -> None:
        self.player.spend_money(money_cost)
        for r_name, amt in res_cost.items():
            self.resources[r_name].amount -= amt

    def buy_building(self, key: str) -> tuple[bool, str]:
        """Achète un nouveau bâtiment non possédé."""
        b = self.buildings.get(key)
        if b is None:
            return False, "Bâtiment introuvable."
        if b.owned:
            return False, f"{b.name} est déjà construit."
        if not self.can_afford(b.buy_cost_money, b.buy_cost_resources):
            return False, f"Ressources ou crédits insuffisants pour construire {b.name}."

        self.pay_costs(b.buy_cost_money, b.buy_cost_resources)
        b.owned = True
        b.level = 1
        self.upgrades_count += 1
        self.prosperity += 6
        self.espoir += 4
        self.clamp_gauges()
        chance_pct = int(round(self.get_arrival_chance() * 100))
        msg = f"Bâtiment construit : {b.name} ({b.describe_passive()}) — Chance d'arrivée : {chance_pct} %."
        self.log(msg)
        return True, msg

    def upgrade_building(self, key: str) -> tuple[bool, str]:
        """Améliore un bâtiment existant, renforce son passif et augmente les chances d'arrivée."""
        b = self.buildings.get(key)
        if b is None or not b.owned:
            return False, "Bâtiment non disponible pour amélioration."
        if b.level >= b.max_level:
            return False, f"{b.name} a atteint son niveau maximum ({b.max_level})."

        money_cost, res_cost = b.get_upgrade_cost()
        if not self.can_afford(money_cost, res_cost):
            return False, f"Ressources ou crédits insuffisants pour améliorer {b.name}."

        self.pay_costs(money_cost, res_cost)
        b.level += 1
        self.upgrades_count += 1
        self.prosperity += 5
        self.espoir += 3
        self.clamp_gauges()
        chance_pct = int(round(self.get_arrival_chance() * 100))
        msg = (
            f"{b.name} amélioré au niveau {b.level}/{b.max_level} ! "
            f"Passif : {b.describe_passive()} | Chance d'arrivée : {chance_pct} %."
        )
        self.log(msg)
        return True, msg

    def _production_multiplier(self) -> float:
        mult = 1.0
        officer_bonus = sum(
            u.get_reflexion_bonus() for u in self.units if isinstance(u, Officer) and u.is_alive
        )
        mult += officer_bonus

        scierie = self.buildings.get("Bois")
        if scierie and scierie.owned:
            mult += scierie.get_passive_value()
        fonderie = self.buildings.get("Acier")
        if fonderie and fonderie.owned:
            mult += fonderie.get_passive_value()

        if self.malcontentment >= 70:
            mult -= 0.15
        elif self.malcontentment <= 25:
            mult += 0.10
        for law in self.active_laws:
            mult *= law.production_mult
        return max(0.3, mult)

    def _food_need_multiplier(self) -> float:
        mult = 1.0
        for law in self.active_laws:
            mult *= law.food_need_mult
        chasse = self.buildings.get("Nourriture")
        if chasse and chasse.owned:
            mult *= max(0.4, 1.0 - chasse.get_passive_value())
        return max(0.2, mult)

    def _heating_cost_multiplier(self) -> float:
        mult = 1.0
        for law in self.active_laws:
            mult *= law.heating_cost_mult
        mine = self.buildings.get("Charbon")
        if mine and mine.owned:
            mult *= max(0.4, 1.0 - mine.get_passive_value())
        return max(0.3, mult)

    def apply_building_passives_start_of_day(self) -> None:
        """Applique les effets passifs quotidiens des bâtiments."""
        fonderie = self.buildings.get("Acier")
        if fonderie and fonderie.owned and fonderie.level >= 2:
            hope_gain = int(round(fonderie.get_passive_value() * 20))
            if hope_gain > 0:
                self.espoir += hope_gain
                self.clamp_gauges()
                self.log(f"{fonderie.name} (Niv.{fonderie.level}) inspire le campement (+{hope_gain} % Espoir).")

    def process_tasks(self) -> None:
        """Exécute les tâches assignées à chaque unité et génère le butin."""
        mult = self._production_multiplier()
        workers_count = 0

        for unit in self.units:
            if not unit.is_alive:
                self.log(f"{unit.name} est KO et ne peut pas travailler.")
                continue

            task = unit.assigned_task
            if task in ("Récolter Charbon", "Récolter Bois", "Récolter Acier"):
                workers_count += 1
                res_name = task.split(" ", 1)[1]
                building = self.buildings[res_name]
                stat_factor = 1.0 + (unit.effective_for() + unit.effective_dex()) * 0.03
                if isinstance(unit, Harpooner):
                    stat_factor += unit.hunt_and_recollect()
                gained = max(1, int(round(building.output_per_worker() * stat_factor * mult)))
                self.resources[res_name].amount += gained
                self.loot_gen.record_success()
                loot_name, rarity = self.loot_gen.generate_harvest_loot(self.catalog)
                self.player.add_consumable(loot_name, 1)
                self.log(f"{unit.name} récolte +{gained} {res_name} et trouve '{loot_name}' ({rarity}).")

            elif task == "Chasser / Nourriture":
                workers_count += 1
                building = self.buildings["Nourriture"]
                stat_factor = 1.0 + (unit.effective_dex() + unit.effective_agi()) * 0.035
                if isinstance(unit, Harpooner):
                    stat_factor += unit.hunt_and_recollect() * 1.35
                gained = max(1, int(round(building.output_per_worker() * stat_factor * mult)))
                self.resources["Nourriture"].amount += gained
                self.loot_gen.record_success()
                loot_name, rarity = self.loot_gen.generate_harvest_loot(self.catalog)
                self.player.add_consumable(loot_name, 1)
                self.log(f"{unit.name} chasse +{gained} Nourriture et trouve '{loot_name}' ({rarity}).")

            elif task == "Soigner / Repos":
                monk_bonus = sum(
                    10 + m.effective_int()
                    for m in self.units
                    if isinstance(m, Monk) and m.is_alive and m != unit
                )
                base_heal = 18 + unit.effective_res() + (monk_bonus // 2 if not isinstance(unit, Monk) else 0)
                healed = unit.heal_pv(base_heal)
                mana_restored = unit.restore_mana(20 + unit.effective_int())
                if unit.sick and random.random() < 0.65:
                    unit.sick = False
                    self.log(f"{unit.name} se remet de sa maladie au repos.")
                self.log(f"{unit.name} se repose (+{healed} PV, +{mana_restored} Mana).")

            elif task == "Garder / Chauffer":
                workers_count += 1
                if isinstance(unit, Sorcerer):
                    boost = unit.stabilize_heating()
                    if boost > 0:
                        self.temperature += boost * 2
                        self.log(
                            f"{unit.name} (Sorcière) canalise son Mana pour stabiliser la zone (+{boost * 2}°C)."
                        )
                    else:
                        self.log(f"{unit.name} patrouille (Mana insuffisant pour stabiliser le chauffage).")
                elif isinstance(unit, Guard):
                    self.espoir += 2
                    self.log(f"{unit.name} (Garde Urbain) sécurise le périmètre (Espoir +2 %).")
                else:
                    mana_gain = unit.restore_mana(10)
                    self.log(f"{unit.name} assure la garde et récupère +{mana_gain} Mana.")

        drain_per_worker = sum(law.pv_drain_per_worker for law in self.active_laws)
        if drain_per_worker > 0 and workers_count > 0:
            for unit in self.units:
                if unit.is_alive and unit.assigned_task != "Soigner / Repos":
                    dmg = unit.take_damage(drain_per_worker)
                    if dmg > 0:
                        self.log(f"{unit.name} subit {dmg} dégâts à cause des horaires lourds.")

    def apply_heating_and_survival(self) -> None:
        """Consomme le Charbon, applique les boosts passifs des bâtiments, gère le froid et la nourriture."""
        base_coal_cost = {0: 0, 1: 4, 2: 9, 3: 16}[self.heating_level]
        coal_cost = int(round(base_coal_cost * self._heating_cost_multiplier()))
        if coal_cost > 0:
            if self.resources["Charbon"].amount >= coal_cost:
                self.resources["Charbon"].amount -= coal_cost
                self.log(f"Chauffage niveau {self.heating_level} : -{coal_cost} Charbon.")
                effective_heat = self.heating_level
            else:
                actual_level = 0
                self.log("Charbon insuffisant ! Le chauffage tombe au niveau 0.")
                effective_heat = actual_level
                self.malcontentment += 8
                self.espoir -= 5
                self.loot_gen.record_failure()
        else:
            effective_heat = 0

        guard_protection = sum(
            int(u.get_defense_bonus() * 10) for u in self.units if isinstance(u, Guard) and u.is_alive
        )
        bastion = self.buildings.get("Bastion_Garde")
        bastion_bonus = int(round(bastion.get_passive_value() * 25)) if (bastion and bastion.owned) else 0
        heat_provided = effective_heat * 6 + guard_protection + bastion_bonus
        felt_temp = self.temperature - 10 + heat_provided

        if felt_temp < 2:
            cold_severity = max(1, (2 - felt_temp) // 2 + 1)
            self.log(f"Froid glacial (ressenti {felt_temp}°C) ! Impact de niveau {cold_severity}.")
            self.malcontentment += 5 * cold_severity
            self.espoir -= 4 * cold_severity
            self.loot_gen.record_failure()

            for unit in self.units:
                if unit.is_alive:
                    dmg = unit.take_damage(5 * cold_severity)
                    if not unit.sick and random.random() < min(0.65, 0.18 * cold_severity):
                        unit.sick = True
                        self.log(f"{unit.name} tombe MALADE à cause du froid (malus de stats) !")
                    elif dmg > 0:
                        self.log(f"{unit.name} perd {dmg} PV à cause du froid.")
        else:
            self.log(f"Température intérieure stable (ressenti {felt_temp}°C).")

        alive_units = [u for u in self.units if u.is_alive]
        food_needed = max(1, int(round(len(alive_units) * 3 * self._food_need_multiplier())))
        if self.resources["Nourriture"].amount >= food_needed:
            self.resources["Nourriture"].amount -= food_needed
            self.log(f"Consommation de {food_needed} Nourriture.")
        else:
            missing = food_needed - self.resources["Nourriture"].amount
            self.resources["Nourriture"].amount = 0
            self.malcontentment += 10
            self.espoir -= 8
            self.loot_gen.record_failure()
            self.log(f"Famine ! Il manque {missing} Nourriture.")
            for unit in alive_units:
                dmg = unit.take_damage(8)
                if dmg > 0:
                    self.log(f"{unit.name} perd {dmg} PV par manque de nourriture.")

        sanctuaire = self.buildings.get("Sanctuaire_Mana")
        sanct_val = sanctuaire.get_passive_value() if (sanctuaire and sanctuaire.owned) else 0.0

        for unit in self.units:
            if not unit.is_alive:
                continue
            if isinstance(unit, Monk):
                regen = unit.regenerate_pv()
                if regen > 0:
                    self.log(f"{unit.name} (Moine) régénère {regen} PV (5 % PV max).")
            if sanct_val > 0:
                pv_g = unit.heal_pv(int(round(sanct_val)))
                mn_g = unit.restore_mana(int(round(sanct_val * 0.75)))
                if pv_g > 0 or mn_g > 0:
                    self.log(f"Sanctuaire des Braises : {unit.name} gagne +{pv_g} PV et +{mn_g} Mana.")

            expired = unit.tick_buffs()
            for exp_name in expired:
                self.log(f"L'effet '{exp_name}' sur {unit.name} a expiré.")

        self.clamp_gauges()

    def apply_law(self, law: Law) -> None:
        self.active_laws.append(law)
        self.espoir += law.espoir_delta
        self.malcontentment += law.malcontent_delta
        self.clamp_gauges()
        self.log(f"Loi promulguée : '{law.title}' — {law.description}")

    def handle_event(self, choice: int | None = None) -> tuple[str, list[str]]:
        """Événements du jour : la probabilité d'Arrivée augmente à chaque amélioration de bâtiment."""
        arrival_prob = self.get_arrival_chance()
        if choice is None:
            if random.random() < arrival_prob:
                event_type = "Arrivée"
            else:
                event_type = random.choice(["Pénurie", "Panne", "Coffre"])
            self._pending_event = event_type
        else:
            event_type = self._pending_event or "Pénurie"

        options: list[str] = []
        role_label, cls_factory = random.choice(RECRUIT_CLASSES)
        candidate_name = f"{role_label[:4]}-J{self.day}"

        if event_type == "Arrivée":
            pct = int(round(arrival_prob * 100))
            options = [
                f"Accueillir un(e) {role_label} ({candidate_name}) — -12 Nourriture, Espoir +7 % (Taux d'arrivée : {pct} %)",
                "Refuser l'entrée pour préserver les stocks — Mécontentement +6 %, +15 crédits",
            ]
            if choice == 1:
                if self.resources["Nourriture"].amount >= 12:
                    self.resources["Nourriture"].amount -= 12
                    new_unit = cls_factory(name=candidate_name)
                    self.units.append(new_unit)
                    self.espoir += 7
                    self.prosperity += 4
                    self.log(f"{new_unit.name} ({role_label}) rejoint le campement !")
                else:
                    self.malcontentment += 5
                    self.log("Pas assez de nourriture pour accueillir le nouveau venu.")
            elif choice == 2:
                self.malcontentment += 6
                self.player.add_money(15)
                self.log("L'arrivant est repoussé ; vous récupérez 15 crédits.")

        elif event_type == "Pénurie":
            options = [
                "Compensations sur les réserves d'Acier (-8 Acier, Mécontentement -4 %)",
                "Laisser la situation se tendre (Mécontentement +10 %, Espoir -6 %)",
            ]
            if choice == 1:
                used = min(self.resources["Acier"].amount, 8)
                self.resources["Acier"].amount -= used
                self.malcontentment -= 4
                self.log(f"Pénurie contenue avec {used} Acier.")
            elif choice == 2:
                self.malcontentment += 10
                self.espoir -= 6
                self.loot_gen.record_failure()
                self.log("La pénurie pèse sur le moral des troupes.")

        elif event_type == "Panne":
            options = [
                "Réparer d'urgence avec -6 Bois et -5 Acier (Espoir +5 %, Prospérité +5)",
                "Reporter la réparation (température -3°C, Mécontentement +7 %)",
            ]
            if choice == 1 and self.resources["Bois"].amount >= 6 and self.resources["Acier"].amount >= 5:
                self.resources["Bois"].amount -= 6
                self.resources["Acier"].amount -= 5
                self.espoir += 5
                self.prosperity += 5
                self.log("Panne réparée avec succès.")
            elif choice == 1:
                self.temperature -= 3
                self.malcontentment += 8
                self.log("Ressources insuffisantes pour réparer : la température baisse de 3°C.")
            elif choice == 2:
                self.temperature -= 3
                self.malcontentment += 7
                self.log("Réparation reportée : la température baisse de 3°C.")

        else:  # Coffre
            options = [
                "Ouvrir le coffre ancien (butin Très rare / Épique / Légendaire)",
                "Le vendre tel quel au marché (+35 crédits, Prospérité +3)",
            ]
            if choice == 1:
                relic_name, rarity, base_val = self.loot_gen.generate_major_loot()
                self.player.add_relic(relic_name, rarity, base_val)
                self.espoir += 7
                self.prosperity += 6
                self.log(f"Coffre ouvert ! Vous obtenez '{relic_name}' (Rareté : {rarity}) !")
            elif choice == 2:
                self.player.add_money(35)
                self.prosperity += 3
                self.log("Coffre vendu sur le marché pour 35 crédits.")

        if choice is not None:
            self._pending_event = None

        self.clamp_gauges()
        return event_type, options

    def advance_day_end(self) -> None:
        self.temperature -= 1
        self.day += 1