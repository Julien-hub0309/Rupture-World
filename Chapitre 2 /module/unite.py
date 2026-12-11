"""Gestion des unités du campement, de leurs statistiques, effets temporaires et classes."""

from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class ActiveBuff:
    """Représente un effet temporaire actif sur une unité."""

    name: str
    remaining_turns: int
    for_bonus: int = 0
    res_bonus: int = 0
    int_bonus: int = 0
    dex_bonus: int = 0
    agi_bonus: int = 0


@dataclass
class Unit:
    """Classe de base représentant un membre du groupe/campement."""

    name: str
    role: str
    max_pv: int
    pv: int
    max_mana: int
    mana: int
    for_str: int
    res: int
    intell: int
    dext: int
    agi: int
    sick: bool = False
    assigned_task: str = "Repos"
    buffs: list[ActiveBuff] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.pv = max(0, min(self.pv, self.max_pv))
        self.mana = max(0, min(self.mana, self.max_mana))

    @property
    def is_alive(self) -> bool:
        return self.pv > 0

    def effective_for(self) -> int:
        sick_malus = -2 if self.sick else 0
        return max(1, self.for_str + sick_malus + sum(b.for_bonus for b in self.buffs))

    def effective_res(self) -> int:
        sick_malus = -2 if self.sick else 0
        return max(1, self.res + sick_malus + sum(b.res_bonus for b in self.buffs))

    def effective_int(self) -> int:
        sick_malus = -2 if self.sick else 0
        return max(1, self.intell + sick_malus + sum(b.int_bonus for b in self.buffs))

    def effective_dex(self) -> int:
        sick_malus = -2 if self.sick else 0
        return max(1, self.dext + sick_malus + sum(b.dex_bonus for b in self.buffs))

    def effective_agi(self) -> int:
        sick_malus = -2 if self.sick else 0
        return max(1, self.agi + sick_malus + sum(b.agi_bonus for b in self.buffs))

    def add_buff(self, buff: ActiveBuff) -> None:
        """Ajoute ou rafraîchit un buff temporaire."""
        for existing in self.buffs:
            if existing.name == buff.name:
                existing.remaining_turns = max(existing.remaining_turns, buff.remaining_turns)
                return
        self.buffs.append(buff)

    def tick_buffs(self) -> list[str]:
        """Décrémente la durée des buffs en fin de tour et retourne ceux qui expirent."""
        expired: list[str] = []
        remaining: list[ActiveBuff] = []
        for buff in self.buffs:
            buff.remaining_turns -= 1
            if buff.remaining_turns > 0:
                remaining.append(buff)
            else:
                expired.append(buff.name)
        self.buffs = remaining
        return expired

    def heal_pv(self, amount: int) -> int:
        """Soigne l'unité et retourne le gain réel de PV."""
        if not self.is_alive or amount <= 0:
            return 0
        old_pv = self.pv
        self.pv = min(self.max_pv, self.pv + amount)
        return self.pv - old_pv

    def take_damage(self, amount: int) -> int:
        """Inflige des dégâts (réduits partiellement par RES) et retourne les dégâts subis."""
        if amount <= 0:
            return 0
        mitigated = max(1, amount - (self.effective_res() // 4))
        old_pv = self.pv
        self.pv = max(0, self.pv - mitigated)
        return old_pv - self.pv

    def restore_mana(self, amount: int) -> int:
        """Restaure du Mana et retourne le gain réel."""
        if amount <= 0:
            return 0
        old_mana = self.mana
        self.mana = min(self.max_mana, self.mana + amount)
        return self.mana - old_mana

    def spend_mana(self, amount: int) -> bool:
        """Consomme du Mana si disponible."""
        if self.mana < amount:
            return False
        self.mana -= amount
        return True

    def get_defense_bonus(self) -> float:
        return self.effective_res() * 0.02

    def get_reflexion_bonus(self) -> float:
        return 0.0

    def stabilize_heating(self) -> int:
        return 0

    def regenerate_pv(self) -> int:
        return 0

    def hunt_and_recollect(self) -> float:
        return (self.effective_dex() + self.effective_agi()) * 0.03

    def __str__(self) -> str:
        status = "MALADE" if self.sick else ("KO" if not self.is_alive else "OK")
        buffs_txt = (
            " [" + ", ".join(f"{b.name}:{b.remaining_turns}t" for b in self.buffs) + "]"
            if self.buffs
            else ""
        )
        return (
            f"{self.name} ({self.role} - {status}) | PV:{self.pv}/{self.max_pv} "
            f"Mana:{self.mana}/{self.max_mana} | FOR:{self.effective_for()} "
            f"RES:{self.effective_res()} INT:{self.effective_int()} "
            f"DEX:{self.effective_dex()} AGI:{self.effective_agi()} | "
            f"Tâche: {self.assigned_task}{buffs_txt}"
        )


class Guard(Unit):
    """Garde Urbain : fort bonus de défense/protection lié à RES."""

    def __init__(self, name: str = "Varek") -> None:
        super().__init__(
            name=name,
            role="Garde Urbain",
            max_pv=120,
            pv=120,
            max_mana=30,
            mana=30,
            for_str=9,
            res=12,
            intell=5,
            dext=6,
            agi=6,
        )

    def get_defense_bonus(self) -> float:
        return round(0.10 + self.effective_res() * 0.025, 3)


class Officer(Unit):
    """Officier : booste le rendement global de l'équipe (bonus type Réflexion)."""

    def __init__(self, name: str = "Sélène") -> None:
        super().__init__(
            name=name,
            role="Officier",
            max_pv=95,
            pv=95,
            max_mana=60,
            mana=60,
            for_str=6,
            res=7,
            intell=11,
            dext=8,
            agi=7,
        )

    def get_reflexion_bonus(self) -> float:
        return round(0.08 + self.effective_int() * 0.02, 3)


class Sorcerer(Unit):
    """Sorcière : utilise son Mana pour stabiliser le chauffage/la zone (lié à INT)."""

    def __init__(self, name: str = "Nyra") -> None:
        super().__init__(
            name=name,
            role="Sorcière",
            max_pv=85,
            pv=85,
            max_mana=110,
            mana=110,
            for_str=4,
            res=6,
            intell=13,
            dext=7,
            agi=7,
        )

    def stabilize_heating(self) -> int:
        mana_cost = 15
        if self.spend_mana(mana_cost):
            return max(1, 1 + self.effective_int() // 6)
        return 0


class Monk(Unit):
    """Moine : régénère 5 % de ses PV par tour et optimise les soins/récupération."""

    def __init__(self, name: str = "Kael") -> None:
        super().__init__(
            name=name,
            role="Moine",
            max_pv=105,
            pv=105,
            max_mana=80,
            mana=80,
            for_str=7,
            res=9,
            intell=9,
            dext=8,
            agi=9,
        )

    def regenerate_pv(self) -> int:
        if not self.is_alive:
            return 0
        regen = max(1, int(self.max_pv * 0.05))
        return self.heal_pv(regen)


class Harpooner(Unit):
    """Harponneur : efficace pour la chasse/récolte (DEX/AGI) et la pose de pièges."""

    def __init__(self, name: str = "Dorian") -> None:
        super().__init__(
            name=name,
            role="Harponneur",
            max_pv=100,
            pv=100,
            max_mana=40,
            mana=40,
            for_str=8,
            res=7,
            intell=6,
            dext=12,
            agi=12,
        )

    def hunt_and_recollect(self) -> float:
        return round(0.15 + (self.effective_dex() + self.effective_agi()) * 0.025, 3)