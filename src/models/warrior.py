"""
warrior.py
Concrete Character subclass: Warrior.
Archetype tank/bruiser — HP dan DEF tinggi, ATK & SPD sedang.
"""

from .character import Character
from .stats import Stats
from .passives import Berserker
from .skills import HeavyStrike, Whirlwind, Slash


class Warrior(Character):
    """Front-line fighter dengan daya tahan tinggi."""

    # Base stats Warrior: tanky (HP & DEF tinggi), ATK & SPD sedang
    BASE_MAX_HP = 250
    BASE_ATK = 30
    BASE_DEF = 25
    BASE_SPD = 15
    BASE_CRIT = 0.05

    def __init__(self, name: str):
        base_stats = Stats(
            max_hp=self.BASE_MAX_HP,
            atk=self.BASE_ATK,
            defense=self.BASE_DEF,
            speed=self.BASE_SPD,
            crit_rate=self.BASE_CRIT,
        )
        super().__init__(name=name, base_stats=base_stats, passive_skill=Berserker())
        self._temp_atk_bonus: int = 0
        
        self.skill_pool = [HeavyStrike(), Whirlwind(), Slash()]

    def get_total_stat_bonus(self) -> dict:
        """Equipment bonus + buff sementara dari passive (Berserker, dll)."""
        bonus = super().get_total_stat_bonus()
        if self._temp_atk_bonus:
            bonus["atk"] = bonus.get("atk", 0) + self._temp_atk_bonus
        return bonus
