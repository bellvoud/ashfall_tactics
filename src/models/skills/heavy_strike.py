"""
heavy_strike.py
Skill aktif Warrior - serangan berat dengan damage lebih tinggi.
"""

from ..skill import Skill


class HeavyStrike(Skill):
    """Serangan lambat tapi mematikan. Damage = user ATK * 1.5."""

    name = "Heavy Strike"
    description = "Serangan kuat dengan ayunan penuh."
    mana_cost = 10

    def execute(self, user, target) -> dict:
        atk = int(user.get_effective_stats().atk * 1.5)
        final_damage = target.base_stats.take_damage(atk)
        return {"damage": final_damage, "target": target.name}
