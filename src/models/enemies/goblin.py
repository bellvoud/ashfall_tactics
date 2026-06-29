"""
goblin.py
Enemy subclass: Goblin.
Skirmisher cepat bersenjata belati — ATK & SPD lumayan, HP & DEF rendah.
"""

from ..character import Character
from ..stats import Stats
from ..skills import DaggerSlash


class Goblin(Character):
    """Goblin bersenjata belati — agresif dan lincah, tapi rapuh."""

    BASE_MAX_HP = 100
    BASE_ATK = 35
    BASE_DEF = 10
    BASE_SPD = 20
    BASE_CRIT = 0.08

    def __init__(self, name: str):
        base_stats = Stats(
            max_hp=self.BASE_MAX_HP,
            atk=self.BASE_ATK,
            defense=self.BASE_DEF,
            speed=self.BASE_SPD,
            crit_rate=self.BASE_CRIT,
        )
        super().__init__(name=name, base_stats=base_stats, passive_skill=None)

        # Enemy langsung punya skill bawaan
        self.learn_skill(DaggerSlash())
