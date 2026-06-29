"""
stats.py
Representasi atribut tempur sebuah Character.
Base stats TIDAK pernah diubah langsung. Gunakan clone_with_bonus()
untuk menghitung effective stats (base + bonus equipment).
"""

from dataclasses import dataclass, field


@dataclass
class Stats:
    """Kumpulan atribut dasar sebuah Character."""

    max_hp: int
    atk: int
    defense: int
    speed: int
    crit_rate: float = 0.05  # 5% default

    hp: int = field(init=False)

    def __post_init__(self):
        self.hp = self.max_hp

    def is_alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, amount: int) -> int:
        """Mengurangi HP, memperhitungkan defense. Mengembalikan damage final."""
        final_damage = max(1, amount - self.defense)
        self.hp = max(0, self.hp - final_damage)
        return final_damage

    def heal(self, amount: int) -> int:
        """Mengembalikan jumlah HP yang benar-benar pulih (terbatas max_hp)."""
        before = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - before

    def clone_with_bonus(self, bonus: dict) -> "Stats":
        """Bikin Stats baru = base stats + bonus (dari equipment), base tidak berubah."""
        new_stats = Stats(
            max_hp=self.max_hp + bonus.get("max_hp", 0),
            atk=self.atk + bonus.get("atk", 0),
            defense=self.defense + bonus.get("defense", 0),
            speed=self.speed + bonus.get("speed", 0),
            crit_rate=self.crit_rate + bonus.get("crit_rate", 0.0),
        )
        new_stats.hp = min(self.hp, new_stats.max_hp)  # HP saat ini ikut, bukan reset full
        return new_stats
