"""
slash.py
Skill aktif dasar Warrior — serangan fisik combo berbasis ATK yang lebih kuat.
Animasi terkait: AttackCombo.png — dihubungkan di Fase 3.
"""

from ..skill import Skill


class Slash(Skill):
    """Tebasan combo. Damage lebih sakit dari normal attack (Multiplier: 1.6x ATK)."""

    name = "Slash"
    description = "Tebasan cepat beruntun menggunakan pedang dengan damage tinggi."
    cost = 15

    def execute(self, user, target) -> dict:
        base_atk = user.get_effective_stats().atk
        
        combo_atk = int(base_atk * 2.0)
        
        final_damage = target.base_stats.take_damage(combo_atk)
        
        return {"damage": final_damage, "target": target.name}