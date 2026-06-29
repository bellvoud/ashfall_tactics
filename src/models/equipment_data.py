"""
equipment_data.py
Koleksi Equipment konkret yang siap dipakai / didrop sebagai reward.
"""

from .item import Equipment, SlotType


# -- Weapons --

iron_sword = Equipment(
    name="Iron Sword",
    slot=SlotType.WEAPON,
    stat_bonus={"atk": 5},
    description="Pedang besi standar. Bonus ATK +5.",
)

# -- Armor --

leather_armor = Equipment(
    name="Leather Armor",
    slot=SlotType.ARMOR,
    stat_bonus={"defense": 3},
    description="Armor kulit ringan. Bonus DEF +3.",
)
