"""
mushroom.py
Enemy subclass: Mushroom.
Tahan banting & lambat, menyerang dengan spora beracun yang mengabaikan
sedikit pertahanan target (lihat SporeAttack).
"""

from ..character import Character
from ..stats import Stats
from ..skills import SporeAttack


class Mushroom(Character):
    """Makhluk jamur — HP & DEF cukup tinggi, tapi lambat."""

    BASE_MAX_HP = 180
    BASE_ATK = 25
    BASE_DEF = 20
    BASE_SPD = 10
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
        self.learn_skill(SporeAttack())
