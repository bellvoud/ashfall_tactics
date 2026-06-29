"""
peck_attack.py
Skill aktif dasar FlyingCreature — serangan paruh sederhana berbasis ATK.
"""

from ..skill import Skill


class PeckAttack(Skill):
    """Serangan paruh cepat. Damage = user ATK."""

    name = "Peck Attack"
    description = "Serangan paruh tajam ke target."
    mana_cost = 0

    def execute(self, user, target) -> dict:
        atk = user.get_effective_stats().atk
        final_damage = target.base_stats.take_damage(atk)
        return {"damage": final_damage, "target": target.name}
