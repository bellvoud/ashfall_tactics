"""
character.py
Base class untuk semua unit tempur (party member maupun musuh).
Composition dari tiga lapisan: Stats, Equipment (opsional), Skill aktif + pasif.
"""

from abc import ABC

from .stats import Stats
from .item import SlotType


class Character(ABC):
    def __init__(self, name: str, base_stats: Stats, passive_skill=None):
        self.name = name
        self.base_stats = base_stats
        self.passive_skill = passive_skill

        self.active_skills: list = []   # Skill yang sudah dimiliki & bisa dipakai
        self.skill_pool: list = []      # Skill yang BISA didapat lewat reward pasca-battle
        self.equipment = {slot: None for slot in SlotType}

    def get_total_stat_bonus(self) -> dict:
        bonus = {}
        for item in self.equipment.values():
            if item is None:
                continue
            for stat_name, value in item.stat_bonus.items():
                bonus[stat_name] = bonus.get(stat_name, 0) + value
        return bonus

    def get_effective_stats(self) -> Stats:
        """Stats yang dipakai battle: base + semua bonus equipment."""
        return self.base_stats.clone_with_bonus(self.get_total_stat_bonus())

    def equip(self, item) -> None:
        self.equipment[item.slot] = item

    def unequip(self, slot: SlotType) -> None:
        self.equipment[slot] = None

    def learn_skill(self, skill) -> None:
        if skill not in self.active_skills:
            self.active_skills.append(skill)

    def is_alive(self) -> bool:
        return self.base_stats.is_alive()

    def __repr__(self):
        return f"<{self.__class__.__name__} '{self.name}' HP:{self.base_stats.hp}/{self.base_stats.max_hp}>"
