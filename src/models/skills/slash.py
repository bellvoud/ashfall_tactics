"""
slash.py
Skill aktif dasar Warrior — serangan fisik sederhana berbasis ATK.
Animasi terkait: Attack.png (4 frame) — dihubungkan di Fase 3.
"""

from ..skill import Skill


class Slash(Skill):
    """Tebasan dasar. Damage = user ATK (effective, sudah termasuk bonus equipment)."""

    name = "Slash"
    description = "Tebasan cepat menggunakan pedang."
    mana_cost = 0

    def execute(self, user, target) -> dict:
        atk = user.get_effective_stats().atk
        final_damage = target.base_stats.take_damage(atk)
        return {"damage": final_damage, "target": target.name}
