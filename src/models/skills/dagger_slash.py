"""
dagger_slash.py
Skill aktif Goblin — serangan belati cepat.
"""

from ..skill import Skill


class DaggerSlash(Skill):
    """Serangan belati cepat. Damage = user ATK."""

    name = "Dagger Slash"
    description = "Serangan cepat menggunakan belati beracun."
    mana_cost = 0

    def execute(self, user, target) -> dict:
        atk = user.get_effective_stats().atk
        final_damage = target.base_stats.take_damage(atk)
        return {"damage": final_damage, "target": target.name}
