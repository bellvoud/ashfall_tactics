"""
sfx_manager.py
Memutar sound effect (one-shot) untuk aksi battle.
"""

import pygame


class SFXManager:
    """Load dan play SFX. Pakai cache supaya tidak reload tiap kali."""

    def __init__(self, asset_dir: str = "assets", volume: float = 0.8):
        self.asset_dir = asset_dir
        self.volume    = volume
        self._cache    = {}

        pygame.mixer.init()

    def play(self, sfx_name: str) -> None:
        """
        Play SFX sekali.
        sfx_name = nama file tanpa path dan ekstensi, misal: 'warrior_slash'
        """
        if sfx_name not in self._cache:
            path = f"{self.asset_dir}/sfx/{sfx_name}.wav"
            try:
                sound = pygame.mixer.Sound(path)
                sound.set_volume(self.volume)
                self._cache[sfx_name] = sound
            except Exception as e:
                print(f"[SFXManager] Gagal load {path}: {e}")
                return
        self._cache[sfx_name].play()