"""
item.py
Item yang bisa didapat dari node Treasure atau reward battle.
Equipment menempel permanen di slot karakter (mempengaruhi effective stats
lewat Stats.clone_with_bonus), Consumable dipakai sekali lalu hilang.
"""

from abc import ABC, abstractmethod
from enum import Enum


class SlotType(Enum):
    WEAPON = "weapon"
    ARMOR = "armor"
    ACCESSORY = "accessory"


class Item(ABC):
    name: str = "Unnamed Item"
    description: str = ""
    rarity: str = "common"


class Equipment(Item):
    """Equipment statis: tempel di slot, bonus stat permanen selama dipakai."""

    def __init__(self, name: str, slot: SlotType, stat_bonus: dict, description: str = ""):
        self.name = name
        self.slot = slot
        self.stat_bonus = stat_bonus  # contoh: {"atk": 5, "speed": 2}
        self.description = description


class Consumable(Item, ABC):
    """Item sekali pakai, hilang dari inventory setelah dipakai."""

    @abstractmethod
    def apply_effect(self, character) -> None:
        raise NotImplementedError
