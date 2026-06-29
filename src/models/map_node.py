"""
map_node.py
Definisi node peta (MapNode) dan peta lantai (FloorMap) untuk sistem roguelike.
"""

from enum import Enum


class NodeType(Enum):
    BATTLE = "BATTLE"
    TREASURE = "TREASURE"
    REST = "REST"
    BOSS = "BOSS"


class MapNode:
    """Representasi satu titik/node di dalam peta."""

    def __init__(self, node_id: str, node_type: NodeType, position: tuple[int, int] = (0, 0)):
        self.id = node_id
        self.node_type = node_type
        self.position = position  # tuple (x, y) untuk koordinat render visual
        self.connections: list[str] = []  # List ID node tujuan yang terhubung dari node ini
        self.is_completed: bool = False

    def add_connection(self, target_node_id: str) -> None:
        """Menambahkan koneksi jalur dari node ini ke node target."""
        if target_node_id not in self.connections:
            self.connections.append(target_node_id)

    def __repr__(self) -> str:
        return f"<MapNode id={self.id} type={self.node_type.value} completed={self.is_completed}>"


class FloorMap:
    """Mengelola struktur grid node dalam satu lantai pertempuran."""

    def __init__(self, layers: list[list[MapNode]] = None):
        self.layers: list[list[MapNode]] = layers if layers is not None else []
        self.current_node: MapNode | None = None

    def get_node_by_id(self, node_id: str) -> MapNode | None:
        """Mencari node berdasarkan ID di seluruh layer."""
        for layer in self.layers:
            for node in layer:
                if node.id == node_id:
                    return node
        return None

    def get_accessible_nodes(self) -> list[MapNode]:
        """
        Mengembalikan daftar node yang dapat dikunjungi dari current_node.
        Jika current_node adalah None, maka node di layer pertama yang dapat diakses.
        """
        if self.current_node is None:
            # Jika belum mulai, layer pertama (index 0) dapat dikunjungi
            return self.layers[0] if self.layers else []
        
        # Cari node berdasarkan ID koneksi dari current_node
        accessible = []
        for conn_id in self.current_node.connections:
            node = self.get_node_by_id(conn_id)
            if node:
                accessible.append(node)
        return accessible

    def move_to(self, node: MapNode) -> bool:
        """
        Pindah ke node tertentu jika node tersebut dapat diakses.
        Mengembalikan True jika sukses.
        """
        accessible = self.get_accessible_nodes()
        if node in accessible:
            self.current_node = node
            return True
        return False

    def __repr__(self) -> str:
        layers_summary = ", ".join(f"L{i}:{len(layer)}" for i, layer in enumerate(self.layers))
        return f"<FloorMap layers=[{layers_summary}] current={self.current_node}>"
