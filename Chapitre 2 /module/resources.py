"""Gestion des ressources, bâtiments, raretés (6 niveaux), loot, consommables et boutique."""

from __future__ import annotations
from dataclasses import dataclass, field
import random
from module.unite import ActiveBuff, Unit

RARITY_LEVELS: list[str] = [
    "Commun",
    "Peu commun",
    "Rare",
    "Très rare",
    "Épique",
    "Légendaire",
]

RARITY_MULTIPLIER: dict[str, float] = {
    "Commun": 1.0,
    "Peu commun": 1.6,
    "Rare": 2.6,
    "Très rare": 4.2,
    "Épique": 6.8,
    "Légendaire": 11.0,
}


@dataclass
class Resource:
    """Ressource de base du campement."""

    name: str
    amount: int
    base_price: int

    def get_price(self, prosperity: int = 50) -> int:
        """Prix influencé par la prospérité de la zone (0 à 100)."""
        factor = 0.7 + (prosperity / 100.0) * 0.8
        return max(1, int(round(self.base_price * factor)))


@dataclass
class Building:
    """Installation/structure de production et/ou de soutien passif."""

    key: str
    name: str
    category: str  # "production" ou "soutien"
    resource_type: str | None
    base_output: int
    buy_cost_money: int
    buy_cost_resources: dict[str, int] = field(default_factory=dict)
    passive_label: str = ""
    passive_type: str = "none"
    passive_base_value: float = 0.0
    passive_per_level: float = 0.0
    arrival_chance_bonus: float = 0.03
    level: int = 1
    max_level: int = 5
    owned: bool = True

    def output_per_worker(self) -> int:
        if not self.owned or self.resource_type is None or self.base_output <= 0:
            return 0
        return int(round(self.base_output * (1.0 + (self.level - 1) * 0.30)))

    def get_passive_value(self) -> float:
        """Valeur actuelle du boost passif selon le niveau du bâtiment."""
        if not self.owned:
            return 0.0
        return round(self.passive_base_value + (self.level - 1) * self.passive_per_level, 3)

    def get_arrival_bonus(self) -> float:
        """Bonus de probabilité d'arrivée d'un nouvel allié apporté par ce bâtiment."""
        if not self.owned:
            return 0.0
        return round(self.arrival_chance_bonus * self.level, 3)

    def get_upgrade_cost(self) -> tuple[int, dict[str, int]]:
        """Retourne (coût en crédits, dict des ressources nécessaires) pour passer au niveau suivant."""
        scale = 1.0 + (self.level - 1) * 0.55
        money_cost = int(round((30 + self.buy_cost_money * 0.45) * scale))
        res_cost: dict[str, int] = {}
        for r_name, base_amt in self.buy_cost_resources.items():
            res_cost[r_name] = max(2, int(round(base_amt * 0.65 * scale)))
        return money_cost, res_cost

    def describe_passive(self) -> str:
        val = self.get_passive_value()
        if self.passive_type == "heat_reduction":
            return f"Chauffage -{int(round(val * 100))} % coût Charbon"
        if self.passive_type == "harvest_boost":
            return f"Récolte +{int(round(val * 100))} % rendement"
        if self.passive_type == "forge_hope":
            return f"Forge +{int(round(val * 100))} % prod. & +{int(round(val * 20))} Espoir/j"
        if self.passive_type == "food_saving":
            return f"Rations -{int(round(val * 100))} % conso. Nourriture"
        if self.passive_type == "defense_shield":
            return f"Défense +{int(round(val * 100))} % & froid atténué"
        if self.passive_type == "sanctuary_regen":
            return f"Soin passif +{int(round(val))} PV & +{int(round(val * 0.75))} Mana/tour"
        if self.passive_type == "scout_arrival":
            return f"Éclaireurs +{int(round(val * 100))} % chance d'arrivée"
        return self.passive_label or "Aucun passif"


def build_initial_buildings() -> dict[str, Building]:
    """Construit les bâtiments de départ et les bâtiments supplémentaires achetable."""
    return {
        "Charbon": Building(
            key="Charbon",
            name="Mine de Charbon",
            category="production",
            resource_type="Charbon",
            base_output=12,
            buy_cost_money=40,
            buy_cost_resources={"Bois": 10, "Acier": 4},
            passive_type="heat_reduction",
            passive_base_value=0.05,
            passive_per_level=0.04,
            arrival_chance_bonus=0.025,
            level=1,
            owned=True,
        ),
        "Bois": Building(
            key="Bois",
            name="Scierie / Forêt",
            category="production",
            resource_type="Bois",
            base_output=10,
            buy_cost_money=35,
            buy_cost_resources={"Charbon": 8, "Acier": 3},
            passive_type="harvest_boost",
            passive_base_value=0.05,
            passive_per_level=0.04,
            arrival_chance_bonus=0.025,
            level=1,
            owned=True,
        ),
        "Acier": Building(
            key="Acier",
            name="Fonderie d'Acier",
            category="production",
            resource_type="Acier",
            base_output=7,
            buy_cost_money=60,
            buy_cost_resources={"Charbon": 12, "Bois": 10},
            passive_type="forge_hope",
            passive_base_value=0.04,
            passive_per_level=0.03,
            arrival_chance_bonus=0.03,
            level=1,
            owned=True,
        ),
        "Nourriture": Building(
            key="Nourriture",
            name="Terrains de Chasse",
            category="production",
            resource_type="Nourriture",
            base_output=14,
            buy_cost_money=35,
            buy_cost_resources={"Bois": 10},
            passive_type="food_saving",
            passive_base_value=0.05,
            passive_per_level=0.04,
            arrival_chance_bonus=0.035,
            level=1,
            owned=True,
        ),
        "Bastion_Garde": Building(
            key="Bastion_Garde",
            name="Bastion de Garde",
            category="soutien",
            resource_type=None,
            base_output=0,
            buy_cost_money=75,
            buy_cost_resources={"Bois": 18, "Acier": 14},
            passive_type="defense_shield",
            passive_base_value=0.12,
            passive_per_level=0.06,
            arrival_chance_bonus=0.04,
            level=1,
            owned=False,
        ),
        "Sanctuaire_Mana": Building(
            key="Sanctuaire_Mana",
            name="Sanctuaire des Braises",
            category="soutien",
            resource_type=None,
            base_output=0,
            buy_cost_money=90,
            buy_cost_resources={"Bois": 14, "Acier": 12, "Mana": 10},
            passive_type="sanctuary_regen",
            passive_base_value=6.0,
            passive_per_level=4.0,
            arrival_chance_bonus=0.045,
            level=1,
            owned=False,
        ),
        "Balise_Refuge": Building(
            key="Balise_Refuge",
            name="Balise du Refuge",
            category="soutien",
            resource_type=None,
            base_output=0,
            buy_cost_money=85,
            buy_cost_resources={"Charbon": 15, "Bois": 15, "Acier": 8},
            passive_type="scout_arrival",
            passive_base_value=0.10,
            passive_per_level=0.06,
            arrival_chance_bonus=0.06,
            level=1,
            owned=False,
        ),
    }


@dataclass
class Consumable:
    """Objet consommable utilisable sur une unité."""

    name: str
    rarity: str
    base_value: int
    description: str
    heal_pv: int = 0
    restore_mana: int = 0
    buff: ActiveBuff | None = None

    def get_price(self, prosperity: int = 50) -> int:
        prosperity_factor = 0.75 + (prosperity / 100.0) * 0.85
        rarity_factor = RARITY_MULTIPLIER.get(self.rarity, 1.0)
        return max(2, int(round(self.base_value * prosperity_factor * rarity_factor)))

    def apply_to(self, unit: Unit) -> str:
        messages: list[str] = []
        if self.heal_pv > 0:
            gained = unit.heal_pv(self.heal_pv)
            if unit.sick and self.heal_pv >= 35:
                unit.sick = False
                messages.append("guérison")
            messages.append(f"+{gained} PV")
        if self.restore_mana > 0:
            gained_m = unit.restore_mana(self.restore_mana)
            messages.append(f"+{gained_m} Mana")
        if self.buff is not None:
            copied_buff = ActiveBuff(
                name=self.buff.name,
                remaining_turns=self.buff.remaining_turns,
                for_bonus=self.buff.for_bonus,
                res_bonus=self.buff.res_bonus,
                int_bonus=self.buff.int_bonus,
                dex_bonus=self.buff.dex_bonus,
                agi_bonus=self.buff.agi_bonus,
            )
            unit.add_buff(copied_buff)
            messages.append(f"buff {copied_buff.name} ({copied_buff.remaining_turns} tours)")
        return f"{unit.name} utilise {self.name} : " + (", ".join(messages) if messages else "aucun effet")


def build_consumable_catalog() -> dict[str, Consumable]:
    """Retourne le catalogue complet des consommables exigés."""
    return {
        "Potion de Vie": Consumable(
            name="Potion de Vie",
            rarity="Commun",
            base_value=14,
            description="Restaure 30 PV.",
            heal_pv=30,
        ),
        "Potion de Vie+": Consumable(
            name="Potion de Vie+",
            rarity="Rare",
            base_value=28,
            description="Restaure 65 PV et aide à dissiper une maladie.",
            heal_pv=65,
        ),
        "Potion de Mana": Consumable(
            name="Potion de Mana",
            rarity="Peu commun",
            base_value=16,
            description="Restaure 35 Mana.",
            restore_mana=35,
        ),
        "Potion de Mana+": Consumable(
            name="Potion de Mana+",
            rarity="Très rare",
            base_value=32,
            description="Restaure 75 Mana.",
            restore_mana=75,
        ),
        "Courage": Consumable(
            name="Courage",
            rarity="Peu commun",
            base_value=22,
            description="+2 FOR et +2 RES pendant 3 tours.",
            buff=ActiveBuff(name="Courage", remaining_turns=3, for_bonus=2, res_bonus=2),
        ),
        "Réflexion": Consumable(
            name="Réflexion",
            rarity="Rare",
            base_value=26,
            description="+3 INT et +3 DEX pendant 3 tours.",
            buff=ActiveBuff(name="Réflexion", remaining_turns=3, int_bonus=3, dex_bonus=3),
        ),
    }


class LootGenerator:
    """Génère du butin selon les 6 niveaux de rareté, les succès passés ou la source majeure."""

    SPECIAL_ITEMS: dict[str, tuple[str, int]] = {
        "Très rare": ("Éclat de Cœur-Forge", 65),
        "Épique": ("Catalyseur d'Éther", 110),
        "Légendaire": ("Relique du Vide Primordial", 190),
    }

    def __init__(self) -> None:
        self.successful_streaks: int = 0

    def record_success(self) -> None:
        self.successful_streaks += 1

    def record_failure(self) -> None:
        self.successful_streaks = max(0, self.successful_streaks - 1)

    def roll_harvest_rarity(self) -> str:
        streak_bonus = min(0.25, self.successful_streaks * 0.03)
        rare_chance = min(0.35, 0.10 + streak_bonus * 0.6)
        uncommon_chance = min(0.50, 0.28 + streak_bonus * 0.4)
        common_chance = max(0.25, 1.0 - rare_chance - uncommon_chance)

        roll = random.random()
        if roll < common_chance:
            return "Commun"
        if roll < common_chance + uncommon_chance:
            return "Peu commun"
        return "Rare"

    def roll_major_rarity(self) -> str:
        roll = random.random()
        if roll < 0.60:
            return "Très rare"
        if roll < 0.90:
            return "Épique"
        return "Légendaire"

    def generate_harvest_loot(self, catalog: dict[str, Consumable]) -> tuple[str, str]:
        rarity = self.roll_harvest_rarity()
        candidates = [item for item in catalog.values() if item.rarity == rarity]
        if candidates:
            chosen = random.choice(candidates)
            return chosen.name, rarity
        return "Potion de Vie", "Commun"

    def generate_major_loot(self) -> tuple[str, str, int]:
        rarity = self.roll_major_rarity()
        name, value = self.SPECIAL_ITEMS[rarity]
        return name, rarity, value


class Player:
    """Portefeuille, inventaire de consommables et artefacts du joueur."""

    def __init__(self, money: int = 150) -> None:
        self.money: int = money
        self.consumables: dict[str, int] = {
            "Potion de Vie": 2,
            "Potion de Mana": 1,
            "Courage": 1,
        }
        self.relics: dict[str, tuple[str, int]] = {}

    def has_money(self, amount: int) -> bool:
        return self.money >= amount

    def spend_money(self, amount: int) -> bool:
        if amount < 0 or self.money < amount:
            return False
        self.money -= amount
        return True

    def add_money(self, amount: int) -> None:
        if amount > 0:
            self.money += amount

    def add_consumable(self, name: str, qty: int = 1) -> None:
        if qty > 0:
            self.consumables[name] = self.consumables.get(name, 0) + qty

    def add_relic(self, name: str, rarity: str, base_value: int) -> None:
        self.relics[name] = (rarity, base_value)


class Shop:
    """Boutique liée à la prospérité de la zone, avec revente à 80 % du prix d'achat."""

    def __init__(self, catalog: dict[str, Consumable]) -> None:
        self.catalog = catalog
        self.stock: dict[str, int] = {name: 3 for name in catalog}

    def get_consumable_buy_price(self, name: str, prosperity: int) -> int:
        item = self.catalog[name]
        return item.get_price(prosperity)

    def get_consumable_sell_price(self, name: str, prosperity: int) -> int:
        buy_price = self.get_consumable_buy_price(name, prosperity)
        return max(1, int(round(buy_price * 0.8)))

    def get_relic_sell_price(self, base_value: int, rarity: str, prosperity: int) -> int:
        prosperity_factor = 0.75 + (prosperity / 100.0) * 0.85
        rarity_factor = RARITY_MULTIPLIER.get(rarity, 1.0)
        buy_equivalent = max(5, int(round(base_value * prosperity_factor * rarity_factor)))
        return max(1, int(round(buy_equivalent * 0.8)))

    def buy_consumable(self, name: str, player: Player, prosperity: int) -> tuple[bool, str]:
        if name not in self.catalog:
            return False, "Objet inconnu."
        if self.stock.get(name, 0) <= 0:
            return False, "Rupture de stock pour cet objet."
        price = self.get_consumable_buy_price(name, prosperity)
        if not player.spend_money(price):
            return False, f"Fonds insuffisants ({price} requis, {player.money} disponibles)."
        self.stock[name] -= 1
        player.add_consumable(name, 1)
        return True, f"Acheté '{name}' pour {price} crédits."

    def sell_consumable(self, name: str, player: Player, prosperity: int) -> tuple[bool, str]:
        if player.consumables.get(name, 0) <= 0:
            return False, "Vous ne possédez pas cet objet."
        sell_price = self.get_consumable_sell_price(name, prosperity)
        player.consumables[name] -= 1
        if player.consumables[name] == 0:
            del player.consumables[name]
        self.stock[name] = self.stock.get(name, 0) + 1
        player.add_money(sell_price)
        return True, f"Vendu '{name}' pour {sell_price} crédits (80 % du prix d'achat)."

    def sell_relic(self, relic_name: str, player: Player, prosperity: int) -> tuple[bool, str]:
        if relic_name not in player.relics:
            return False, "Relique introuvable."
        rarity, base_value = player.relics.pop(relic_name)
        sell_price = self.get_relic_sell_price(base_value, rarity, prosperity)
        player.add_money(sell_price)
        return True, f"Vendu '{relic_name}' ({rarity}) pour {sell_price} crédits."

    def buy_resource(
        self, res_name: str, qty: int, resources: dict[str, Resource], player: Player, prosperity: int
    ) -> tuple[bool, str]:
        if res_name not in resources or qty <= 0:
            return False, "Ressource ou quantité invalide."
        unit_price = resources[res_name].get_price(prosperity)
        total_price = unit_price * qty
        if not player.spend_money(total_price):
            return False, f"Fonds insuffisants ({total_price} requis, {player.money} disponibles)."
        resources[res_name].amount += qty
        return True, f"Acheté {qty} {res_name} pour {total_price} crédits."

    def sell_resource(
        self, res_name: str, qty: int, resources: dict[str, Resource], player: Player, prosperity: int
    ) -> tuple[bool, str]:
        if res_name not in resources or qty <= 0:
            return False, "Ressource ou quantité invalide."
        res = resources[res_name]
        if res.amount < qty:
            return False, f"Stock insuffisant de {res_name} ({res.amount} disponibles)."
        unit_buy_price = res.get_price(prosperity)
        unit_sell_price = max(1, int(round(unit_buy_price * 0.8)))
        total_gain = unit_sell_price * qty
        res.amount -= qty
        player.add_money(total_gain)
        return True, f"Vendu {qty} {res_name} pour {total_gain} crédits."