"""
spore_attack.py
Skill aktif Mushroom — menyemburkan spora beracun.
"""

from ..skill import Skill


class SporeAttack(Skill):
    """Semburan spora. Damage = user ATK."""

    name = "Spore Attack"
    description = "Menyemburkan spora beracun yang mengabaikan sedikit pertahanan."
    mana_cost = 0

    def execute(self, user, target) -> dict:
        # Sedikit abaikan DEF target (kurangi defense target sebanyak 20% secara logic sementara saat hitung damage)
        effective_defense = max(0, int(target.base_stats.defense * 0.8))
        atk = user.get_effective_stats().atk
        
        # Hitung damage final manual karena kita memodifikasi defense
        final_damage = max(1, atk - effective_defense)
        target.base_stats.hp = max(0, target.base_stats.hp - final_damage)
        
        return {"damage": final_damage, "target": target.name}
