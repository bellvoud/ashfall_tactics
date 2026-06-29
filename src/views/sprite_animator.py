"""
sprite_animator.py
Loader untuk sprite sheet grid seragam (tiap sel ukurannya sama, misal 100x100),
tapi jumlah frame yang TERPAKAI per baris boleh berbeda -- sesuai animasi
(idle bisa 6 frame, walk bisa 8 frame, dst).
"""

from dataclasses import dataclass
import pygame


@dataclass
class AnimationDef:
    row: int
    frame_count: int
    frame_duration: float = 0.12  # detik per frame, sesuaikan per animasi nanti


class SpriteSheet:
    """Wrapper sekali load untuk seluruh sprite sheet (1 file PNG)."""

    def __init__(self, path: str, cell_width: int, cell_height: int):
        self.sheet = pygame.image.load(path).convert_alpha()
        self.cell_width = cell_width
        self.cell_height = cell_height

    def get_cell(self, row: int, col: int) -> pygame.Surface:
        rect = pygame.Rect(
            col * self.cell_width,
            row * self.cell_height,
            self.cell_width,
            self.cell_height,
        )
        return self.sheet.subsurface(rect)


class SpriteAnimator:
    """Mainkan satu animasi (1 baris tertentu) dari SpriteSheet."""

    def __init__(self, sheet: SpriteSheet, animation: AnimationDef):
        self.sheet = sheet
        self.animation = animation
        self.current_frame = 0
        self.timer = 0.0

    def set_animation(self, animation: AnimationDef, sheet: SpriteSheet = None) -> None:
        """Ganti animasi yang dimainkan. Sertakan `sheet` baru kalau animasi
        berasal dari file yang berbeda (pola multi-file, lihat AnimationSet)."""
        self.animation = animation
        if sheet is not None:
            self.sheet = sheet
        self.current_frame = 0
        self.timer = 0.0

    def update(self, dt: float) -> None:
        self.timer += dt
        if self.timer >= self.animation.frame_duration:
            self.timer = 0.0
            self.current_frame = (self.current_frame + 1) % self.animation.frame_count

    def current_surface(self) -> pygame.Surface:
        return self.sheet.get_cell(self.animation.row, self.current_frame)


class AnimationSet:
    """
    Kumpulan animasi untuk satu karakter, dengan pola: SATU FILE PER ANIMASI
    (beda dengan SpriteSheet biasa yang satu file banyak baris). Tiap file
    cuma punya 1 baris (row=0), kolom = frame.

    Cocok untuk asset seperti Knight (Idle.png, Attack.png, dst terpisah).
    """

    def __init__(self, base_dir: str, cell_width: int, cell_height: int, animations: dict):
        """
        animations: dict nama_animasi -> {"file": "Idle.png", "frame_count": 10}
        """
        self.cell_width = cell_width
        self.cell_height = cell_height
        self._sheets: dict = {}
        self._frame_counts: dict = {}
        for name, info in animations.items():
            path = f"{base_dir}/{info['file']}"
            self._sheets[name] = SpriteSheet(path, cell_width, cell_height)
            self._frame_counts[name] = info["frame_count"]

    def get_animator(self, name: str, frame_duration: float = 0.1) -> SpriteAnimator:
        """Bikin SpriteAnimator baru untuk animasi bernama `name`."""
        sheet = self._sheets[name]
        animation = AnimationDef(row=0, frame_count=self._frame_counts[name], frame_duration=frame_duration)
        return SpriteAnimator(sheet, animation)

    def switch_animator(self, animator: SpriteAnimator, name: str, frame_duration: float = 0.1) -> None:
        """Ganti animasi yang sedang dimainkan oleh SpriteAnimator yang sudah ada
        (dipakai saat battle, misal dari 'idle' ke 'attack1')."""
        sheet = self._sheets[name]
        animation = AnimationDef(row=0, frame_count=self._frame_counts[name], frame_duration=frame_duration)
        animator.set_animation(animation, sheet=sheet)
