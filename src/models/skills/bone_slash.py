"""
bone_slash.py
Skill aktif Skeleton — tebasan tulang tajam.
"""

from ..skill import Skill


class BoneSlash(Skill):
    """Tebasan pedang tulang karatan. Damage = user ATK."""

    name = "Bone Slash"
    description = "Tebasan pedang berkarat dengan kekuatan tulang rapuh."
    mana_cost = 0

    def execute(self, user, target) -> dict:
        atk = user.get_effective_stats().atk
        final_damage = target.base_stats.take_damage(atk)
        return {"damage": final_damage, "target": target.name}
