"""
map_renderer.py
Merender visualisasi FloorMap ke layar Pygame.
Menggambar node-node, garis koneksi, status penyelesaian, dan menangani input mouse klik.
"""

import math
import pygame
from models.map_node import MapNode, NodeType, FloorMap

# Warna-warna node berdasarkan tipenya
NODE_COLORS = {
    NodeType.BATTLE: (231, 76, 60),      # Merah
    NodeType.TREASURE: (241, 196, 15),   # Kuning/Emas
    NodeType.REST: (52, 152, 219),       # Biru
    NodeType.BOSS: (155, 89, 182),       # Ungu
}

_cached_fonts = {}


def _get_font(size: int) -> pygame.font.Font:
    """Helper untuk mengambil font cache."""
    if size not in _cached_fonts:
        _cached_fonts[size] = pygame.font.SysFont(None, size)
    return _cached_fonts[size]


class MapRenderer:
    """Menggambar map dan mendeteksi klik mouse pada node map."""

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.node_radius = 28

    def draw_map(self, floor_map: FloorMap) -> None:
        """Gambar peta lantai: background, garis koneksi, lalu lingkaran node."""
        # 1. Background gelap polos
        self.screen.fill((20, 20, 30))

        # Kumpulkan node yang bisa dikunjungi dari posisi sekarang
        accessible_nodes = floor_map.get_accessible_nodes()

        # 2. Gambar Garis Penghubung (Koneksi)
        for layer in floor_map.layers:
            for node in layer:
                start_pos = node.position
                for conn_id in node.connections:
                    target_node = floor_map.get_node_by_id(conn_id)
                    if target_node:
                        end_pos = target_node.position
                        # Jika node awal completed dan target adalah node yang bisa diakses,
                        # gambar garis lebih terang, jika tidak lebih redup
                        is_active_path = node.is_completed or node == floor_map.current_node
                        line_color = (220, 220, 220) if is_active_path else (70, 70, 85)
                        line_width = 3 if is_active_path else 2
                        pygame.draw.line(self.screen, line_color, start_pos, end_pos, line_width)

        # 3. Gambar Bulatan Node & Labelnya
        for layer in floor_map.layers:
            for node in layer:
                x, y = node.position
                is_accessible = node in accessible_nodes
                is_current = node == floor_map.current_node

                # Tentukan warna dasar node
                base_color = NODE_COLORS.get(node.node_type, (150, 150, 150))
                
                # Jika node selesai, redupkan warnanya sedikit
                if node.is_completed:
                    # Padukan warna dasar dengan abu-abu
                    base_color = (
                        (base_color[0] + 80) // 2,
                        (base_color[1] + 80) // 2,
                        (base_color[2] + 80) // 2
                    )

                # A. Menggambar Lingkaran Node
                pygame.draw.circle(self.screen, base_color, (x, y), self.node_radius)

                # B. Efek / Border Khusus
                if is_current:
                    # Node aktif saat ini diberi border tebal warna putih
                    pygame.draw.circle(self.screen, (255, 255, 255), (x, y), self.node_radius, 4)
                elif is_accessible:
                    # Node yang bisa diakses berkedip/glowing (border kuning)
                    pygame.draw.circle(self.screen, (241, 196, 15), (x, y), self.node_radius, 3)
                else:
                    # Node biasa diberi border abu-abu tipis
                    pygame.draw.circle(self.screen, (80, 80, 95), (x, y), self.node_radius, 1)

                # C. Gambar Tanda Ceklis / Selesai jika is_completed
                if node.is_completed:
                    # Gambar tanda silang 'X' atau tanda centang sederhana
                    # Di sini kita gambar lingkaran dalam warna hijau gelap untuk menandakan selesai
                    pygame.draw.circle(self.screen, (46, 204, 113), (x, y), 8)

                # D. Label Teks tipe node di bawah lingkaran
                font = _get_font(18)
                label_text = node.node_type.value
                text_surf = font.render(label_text, True, (240, 240, 240))
                text_rect = text_surf.get_rect(midtop=(x, y + self.node_radius + 6))
                
                # Highlight teks jika bisa diakses
                if is_accessible:
                    # Tambah background kecil di bawah teks untuk highlight
                    padding_rect = text_rect.inflate(8, 4)
                    pygame.draw.rect(self.screen, (241, 196, 15), padding_rect, border_radius=4)
                    text_surf = font.render(label_text, True, (20, 20, 30))
                
                self.screen.blit(text_surf, text_rect)

        # 4. Informasi tambahan navigasi di atas layar
        font_large = _get_font(24)
        info_str = "PILIH NODE SELANJUTNYA UNTUK MELANJUTKAN"
        if floor_map.current_node is None:
            info_str = "PILIH NODE START UNTUK MEMULAI RUN"
        info_surf = font_large.render(info_str, True, (241, 196, 15))
        self.screen.blit(info_surf, info_surf.get_rect(midtop=(self.screen.get_width() // 2, 25)))

    def handle_click(self, floor_map: FloorMap, mouse_pos: tuple[int, int]) -> MapNode | None:
        """
        Mengecek apakah mouse mengklik salah satu node yang valid untuk dikunjungi.
        Mengembalikan MapNode jika diklik, jika tidak mengembalikan None.
        """
        accessible_nodes = floor_map.get_accessible_nodes()
        mx, my = mouse_pos

        for layer in floor_map.layers:
            for node in layer:
                nx, ny = node.position
                distance = math.hypot(nx - mx, ny - my)
                # Jika dalam jangkauan klik node
                if distance <= self.node_radius:
                    # Hanya kembalikan node jika ia bisa diakses dari posisi saat ini
                    if node in accessible_nodes:
                        return node
        return None
