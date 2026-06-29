"""
flying_creature.py
Enemy subclass: FlyingCreature.
Stats lebih rendah dari Warrior — cepat tapi rapuh.
"""

from ..character import Character
from ..stats import Stats
from ..skills import PeckAttack


class FlyingCreature(Character):
    """Makhluk terbang kecil — cepat tapi HP & DEF rendah."""

    BASE_MAX_HP = 120
    BASE_ATK = 25
    BASE_DEF = 8
    BASE_SPD = 22
    BASE_CRIT = 0.05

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
        self.learn_skill(PeckAttack())
