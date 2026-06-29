"""
skeleton.py
Enemy subclass: Skeleton.
Prajurit undead bersenjata pedang tulang & perisai — paling balanced/tanky
di antara enemy non-boss, DEF lebih tinggi karena membawa perisai.
"""

from ..character import Character
from ..stats import Stats
from ..skills import BoneSlash


class Skeleton(Character):
    """Prajurit tulang bersenjata pedang & perisai — tahan banting, balanced."""

    BASE_MAX_HP = 140
    BASE_ATK = 30
    BASE_DEF = 20
    BASE_SPD = 12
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
        self.learn_skill(BoneSlash())
