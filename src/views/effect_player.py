"""
effect_player.py
Merender efek visual spritesheet (one-shot animation) di posisi tertentu.
Mendukung pemilihan baris (row) tertentu pada gambar spritesheet.
"""

import pygame


class EffectInstance:
    """Satu instance efek yang sedang berjalan."""

    def __init__(self, frames: list, x: int, y: int, frame_duration: float = 0.06, scale: float = 2.0):
        self.frames         = frames
        self.x              = x
        self.y              = y
        self.frame_duration = frame_duration
        self.scale          = scale
        self.current_frame  = 0
        self.timer          = 0.0
        self.done           = False

    def update(self, dt: float) -> None:
        if self.done:
            return
        self.timer += dt
        if self.timer >= self.frame_duration:
            self.timer -= self.frame_duration
            self.current_frame += 1
            if self.current_frame >= len(self.frames):
                self.done = True

    def draw(self, screen: pygame.Surface) -> None:
        if self.done or self.current_frame >= len(self.frames):
            return
        surf = self.frames[self.current_frame]
        if self.scale != 1.0:
            w = int(surf.get_width()  * self.scale)
            h = int(surf.get_height() * self.scale)
            surf = pygame.transform.scale(surf, (w, h))
        rect = surf.get_rect(center=(self.x, self.y))
        screen.blit(surf, rect)


class EffectPlayer:
    """
    Load dan mainkan efek visual spritesheet one-shot.
    Panggil play() saat impact, update() tiap frame, draw() saat render.
    """

    def __init__(self, asset_dir: str = "assets"):
        self.asset_dir  = asset_dir
        self._cache     = {}  # Key diubah menjadi Tuple (path, row) agar aman saat caching
        self._active    = []

    def _load_frames(self, path: str, frame_w: int, frame_h: int, row: int = None) -> list:
        """Load spritesheet dan potong jadi list of Surface. Bisa memilih baris tertentu jika row diisi."""
        cache_key = (path, row)
        if cache_key in self._cache:
            return self._cache[cache_key]
        try:
            sheet  = pygame.image.load(path).convert_alpha()
            cols   = sheet.get_width()  // frame_w
            rows   = sheet.get_height() // frame_h
            frames = []
            
            # Tentukan baris mana saja yang akan dipotong dan diproses
            if row is not None:
                if row < rows:
                    rows_to_process = [row] # Hanya ambil baris yang dipilih
                else:
                    print(f"[EffectPlayer] Warning: Indeks row {row} melampaui batas gambar {path}. Total baris: {rows}")
                    rows_to_process = []
            else:
                rows_to_process = list(range(rows)) # Ambil semua baris jika row tidak ditentukan
                
            for r in rows_to_process:
                for col in range(cols):
                    rect  = pygame.Rect(col * frame_w, r * frame_h, frame_w, frame_h)
                    frame = sheet.subsurface(rect).copy()
                    # Skip frame kosong (semua transparan)
                    if frame.get_bounding_rect().width > 0:
                        frames.append(frame)
                        
            self._cache[cache_key] = frames
            return frames
        except Exception as e:
            print(f"[EffectPlayer] Gagal load {path}: {e}")
            return []

    def play(self, effect_name: str, x: int, y: int,
             frame_w: int, frame_h: int,
             frame_duration: float = 0.06, scale: float = 2.0, row: int = None) -> None:
        """
        Mainkan efek di posisi (x, y).
        effect_name = nama file tanpa path dan ekstensi, misal: 'warrior_slash'
        row = indeks baris (0 untuk baris ke-1, 1 untuk baris ke-2, 2 untuk baris ke-3, dst)
        """
        path   = f"{self.asset_dir}/effects/{effect_name}.png"
        frames = self._load_frames(path, frame_w, frame_h, row)
        if frames:
            self._active.append(EffectInstance(frames, x, y, frame_duration, scale))

    def update(self, dt: float) -> None:
        for fx in self._active:
            fx.update(dt)
        self._active = [fx for fx in self._active if not fx.done]

    def draw(self, screen: pygame.Surface) -> None:
        for fx in self._active:
            fx.draw(screen)