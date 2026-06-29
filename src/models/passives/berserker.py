"""
berserker.py
Passive skill unik Warrior — ATK meningkat saat HP kritis.
"""

from ..skill import PassiveSkill


class Berserker(PassiveSkill):
    """Saat HP di bawah 30%, ATK naik drastis sebagai buff sementara."""

    name = "Berserker"
    description = "ATK meningkat saat HP di bawah 30%."

    ATK_BONUS = 15          # TODO: tuning
    HP_THRESHOLD = 0.30     # 30% max HP

    def on_take_damage(self, character, amount: int) -> None:
        """Cek HP setelah menerima damage; aktifkan/deaktifkan buff."""
        ratio = character.base_stats.hp / character.base_stats.max_hp

        if ratio < self.HP_THRESHOLD:
            if getattr(character, "_temp_atk_bonus", 0) == 0:
                character._temp_atk_bonus = self.ATK_BONUS
        else:
            # HP kembali di atas threshold (misal karena heal) → buff hilang
            character._temp_atk_bonus = 0
