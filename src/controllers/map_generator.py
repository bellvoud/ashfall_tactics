"""
map_generator.py
Generator struktur peta lantai acak untuk roguelike.

Sistem 3 Act (Babak):
  Act 1 (Lantai 1-2) : Musuh lemah, banyak node untuk eksplorasi
  Act 2 (Lantai 3-4) : Musuh sedang
  Act 3 (Lantai 5+)  : Musuh kuat / elite

Layout tiap lantai:
  - Layer 0 (Start)   : 1 Node
  - Layer 1 (Path A)  : 2 Node bercabang
  - Layer 2 (Path B)  : 3 Node (lebih banyak pilihan)
  - Layer 3 (Path C)  : 2 Node konvergen
  - Layer 4 (Boss)    : 1 Node Boss
"""

import random
from models.map_node import MapNode, NodeType, FloorMap

SCREEN_WIDTH  = 1024
SCREEN_HEIGHT = 576


def get_act(floor_number: int) -> int:
    """Tentukan babak berdasarkan nomor lantai."""
    if floor_number <= 2:
        return 1
    elif floor_number <= 4:
        return 2
    else:
        return 3


def _node_pool_for_act(act: int) -> list:
    """
    Kembalikan bobot pilihan tipe node sesuai babak.
    Act 1: lebih banyak REST & TREASURE (lebih santai)
    Act 2: campuran
    Act 3: lebih banyak BATTLE (keras)
    """
    if act == 1:
        return (
            [NodeType.BATTLE]   * 3 +
            [NodeType.TREASURE] * 3 +
            [NodeType.REST]     * 4
        )
    elif act == 2:
        return (
            [NodeType.BATTLE]   * 5 +
            [NodeType.TREASURE] * 3 +
            [NodeType.REST]     * 2
        )
    else:  # act 3
        return (
            [NodeType.BATTLE]   * 7 +
            [NodeType.TREASURE] * 2 +
            [NodeType.REST]     * 1
        )


def generate_floor(floor_number: int) -> FloorMap:
    """
    Membuat struktur FloorMap dengan 5 layer dan lebih banyak node.

    Layout (x-position spread dari kiri ke kanan):
      Layer 0: Start  (x=110)  - 1 node
      Layer 1: A      (x=280)  - 2 node
      Layer 2: B      (x=450)  - 3 node
      Layer 3: C      (x=620)  - 2 node
      Layer 4: Boss   (x=870)  - 1 node
    """
    act  = get_act(floor_number)
    pool = _node_pool_for_act(act)

    fid = f"f{floor_number}"

    # --- Layer 0: Start ---
    start_type = random.choice([NodeType.BATTLE, NodeType.REST])
    start_node = MapNode(
        node_id=f"{fid}_start",
        node_type=start_type,
        position=(110, SCREEN_HEIGHT // 2),
    )

    # --- Layer 1: 2 node (atas & bawah) ---
    layer1_y = [SCREEN_HEIGHT // 2 - 100, SCREEN_HEIGHT // 2 + 100]
    layer1 = []
    for i in range(2):
        n = MapNode(
            node_id=f"{fid}_a{i}",
            node_type=random.choice(pool),
            position=(280, layer1_y[i]),
        )
        layer1.append(n)

    # --- Layer 2: 3 node (atas, tengah, bawah) ---
    layer2_y = [SCREEN_HEIGHT // 2 - 140, SCREEN_HEIGHT // 2, SCREEN_HEIGHT // 2 + 140]
    layer2 = []
    for i in range(3):
        n = MapNode(
            node_id=f"{fid}_b{i}",
            node_type=random.choice(pool),
            position=(450, layer2_y[i]),
        )
        layer2.append(n)

    # --- Layer 3: 2 node konvergen ---
    layer3_y = [SCREEN_HEIGHT // 2 - 80, SCREEN_HEIGHT // 2 + 80]
    layer3 = []
    for i in range(2):
        n = MapNode(
            node_id=f"{fid}_c{i}",
            node_type=random.choice(pool),
            position=(640, layer3_y[i]),
        )
        layer3.append(n)

    # --- Layer 4: Boss ---
    boss_node = MapNode(
        node_id=f"{fid}_boss",
        node_type=NodeType.BOSS,
        position=(870, SCREEN_HEIGHT // 2),
    )

    # --- Koneksi ---
    # Start → semua Layer 1
    for n in layer1:
        start_node.add_connection(n.id)

    # Layer 1 atas   → Layer 2 atas & tengah
    layer1[0].add_connection(layer2[0].id)
    layer1[0].add_connection(layer2[1].id)
    # Layer 1 bawah  → Layer 2 tengah & bawah
    layer1[1].add_connection(layer2[1].id)
    layer1[1].add_connection(layer2[2].id)

    # Layer 2 → Layer 3 (silang untuk variasi)
    layer2[0].add_connection(layer3[0].id)
    layer2[1].add_connection(layer3[0].id)
    layer2[1].add_connection(layer3[1].id)
    layer2[2].add_connection(layer3[1].id)

    # Layer 3 → Boss
    for n in layer3:
        n.add_connection(boss_node.id)

    # --- Bangun FloorMap ---
    layers = [
        [start_node],
        layer1,
        layer2,
        layer3,
        [boss_node],
    ]
    return FloorMap(layers)
