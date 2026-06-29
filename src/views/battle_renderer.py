import pygame
import random

SPRITE_SCALE = 4.0

BACKGROUND_FILES = [
    "assets/backgrounds/mystic_forest.png",
    "assets/backgrounds/castle_hall.png",
    "assets/backgrounds/graveyard_gate.png",
    "assets/backgrounds/graveyard_stones.png",
]

GROUND_Y_RATIO = 0.65
ENEMY_Y_EXTRA = 200 #fix height musuh


class BattleRenderer:
    """Merender background dan sprite karakter saat battle."""

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.screen_width, self.screen_height = screen.get_size()
        self.background = None

    def randomize_background(self) -> None:
        """Pilih background secara acak dan load ke memori."""
        bg_path = random.choice(BACKGROUND_FILES)
        bg_image = pygame.image.load(bg_path).convert()
        self.background = pygame.transform.scale(bg_image, (self.screen_width, self.screen_height))

    def draw_battle(self, party: list, enemies: list) -> None:
        """Gambar background lalu sprite karakter."""
        # 1. Background
        if self.background:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill((20, 20, 30))

        ground_y = int(self.screen_height * GROUND_Y_RATIO)

        # 2. Party (kiri)
        for i, char in enumerate(party):
            if char.is_alive() and hasattr(char, "animator"):
                if hasattr(char, "position") and char.position:
                    x, _ = char.position
                else:
                    x = 200 - (i * 50)
                y = ground_y

                surface = char.animator.current_surface()
                scaled = pygame.transform.scale(
                    surface,
                    (int(surface.get_width() * SPRITE_SCALE), int(surface.get_height() * SPRITE_SCALE))
                )
                rect = scaled.get_rect(midbottom=(x, y))
                self.screen.blit(scaled, rect)

        # 3. Enemies (kanan)
        enemy_count = len(enemies)
        spacing = min(130, 500 // max(enemy_count, 1))
        base_x = self.screen_width - 150

        for i, char in enumerate(enemies):
            if char.is_alive() and hasattr(char, "animator"):
                if hasattr(char, "position") and char.position:
                    x, _ = char.position
                else:
                    x = base_x - (i * spacing)
                y = ground_y + ENEMY_Y_EXTRA   # ← enemy didorong ke bawah

                surface = char.animator.current_surface()
                scaled = pygame.transform.scale(
                    surface,
                    (int(surface.get_width() * SPRITE_SCALE), int(surface.get_height() * SPRITE_SCALE))
                )
                flipped = pygame.transform.flip(scaled, True, False)
                rect = flipped.get_rect(midbottom=(x, y))
                self.screen.blit(flipped, rect)