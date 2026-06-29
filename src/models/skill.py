"""
skill.py
Skill aktif (dipilih pemain saat battle) dan Skill pasif (otomatis bereaksi
terhadap event battle, satu per Character class sebagai identitas unik).
"""

from abc import ABC, abstractmethod


class Skill(ABC):
    """Skill aktif yang dipilih pemain di giliran battle."""

    name: str = "Unnamed Skill"
    description: str = ""
    mana_cost: int = 0
    is_aoe: bool = False

    @abstractmethod
    def execute(self, user, target) -> dict:
        """
        Jalankan efek skill.
        Return dict ringkas buat keperluan UI/log, contoh:
        {"damage": 25, "crit": False, "target": target.name}
        """
        raise NotImplementedError

    def can_use(self, user) -> bool:
        return True


class PassiveSkill(ABC):
    """
    Skill pasif unik per Character class. Tiap method di bawah adalah
    'hook' yang dipanggil BattleManager di titik yang sesuai.
    Override HANYA method yang relevan -- sisanya default no-op (aman).
    """

    name: str = "Unnamed Passive"
    description: str = ""

    def on_battle_start(self, character) -> None:
        pass

    def on_turn_start(self, character) -> None:
        pass

    def on_take_damage(self, character, amount: int) -> None:
        pass

    def on_kill_enemy(self, character, enemy) -> None:
        pass
