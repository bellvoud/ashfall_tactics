"""
whirlwind.py
Skill aktif Warrior - serangan berputar mengenai semua musuh sekaligus.
AOE: tidak perlu memilih target, otomatis menyerang semua musuh hidup.
"""

from ..skill import Skill


class Whirlwind(Skill):
    """Serangan berputar AOE. Damage = user ATK * 1.2 ke semua musuh."""

    name = "Whirlwind"
    description = "Serangan berputar yang menyapu semua lawan."
    mana_cost = 0
    is_aoe = True   # ← AOE flag: skip target choosing

    def execute(self, user, target) -> dict:
        """target bisa single karakter atau list karakter (AOE)."""
        atk = int(user.get_effective_stats().atk * 1.2)
        if isinstance(target, list):
            total = 0
            names = []
            for t in target:
                if t.is_alive():
                    dmg = t.base_stats.take_damage(atk)
                    total += dmg
                    names.append(t.name)
            return {"damage": total, "target": ", ".join(names), "aoe": True}
        else:
            final_damage = target.base_stats.take_damage(atk)
            return {"damage": final_damage, "target": target.name, "aoe": True}
