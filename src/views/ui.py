import pygame

_cached_fonts = {}

def _get_font(size: int) -> pygame.font.Font:
    if size not in _cached_fonts:
        _cached_fonts[size] = pygame.font.SysFont(None, size)
    return _cached_fonts[size]


def draw_hp_bar(screen: pygame.Surface, character, x: int, y: int,
                width: int = 150, height: int = 15) -> None:
    stats  = character.base_stats
    max_hp = stats.max_hp
    hp     = stats.hp

    ratio = max(0.0, min(1.0, hp / max_hp)) if max_hp > 0 else 0.0

    bg_rect = pygame.Rect(x, y, width, height)
    pygame.draw.rect(screen, (50, 50, 50), bg_rect)
    pygame.draw.rect(screen, (100, 0, 0), bg_rect.inflate(-2, -2))

    fg_width = int((width - 4) * ratio)
    if fg_width > 0:
        fg_rect = pygame.Rect(x + 2, y + 2, fg_width, height - 4)
        color = (46, 204, 113) if ratio > 0.3 else (231, 76, 60)
        pygame.draw.rect(screen, color, fg_rect)

    font      = _get_font(18)
    text_surf = font.render(f"{character.name}  {hp}/{max_hp}", True, (255, 255, 255))
    screen.blit(text_surf, (x, y - 20))


def draw_menu(screen: pygame.Surface, options: list, selected_index: int,
              x: int, y: int, title: str = None) -> None:
    font        = _get_font(24)
    item_height = 28

    if title:
        title_font = _get_font(22)
        title_surf = title_font.render(title, True, (241, 196, 15))
        screen.blit(title_surf, (x - 15, y - 40))

    max_text_width = max(
        font.size(f"> {opt}")[0] for opt in options
    ) if options else 100
    max_width = max_text_width + 30
    total_height = len(options) * item_height + 20
    box_rect     = pygame.Rect(x - 15, y - 10, max_width, total_height)

    bg_surface = pygame.Surface((box_rect.width, box_rect.height), pygame.SRCALPHA)
    bg_surface.fill((0, 0, 0, 180))
    screen.blit(bg_surface, box_rect.topleft)
    pygame.draw.rect(screen, (255, 255, 255), box_rect, 1)

    for i, option in enumerate(options):
        if i == selected_index:
            text_str = f"> {option}"
            color    = (241, 196, 15)
        else:
            text_str = f"  {option}"
            color    = (255, 255, 255)

        text_surf = font.render(text_str, True, color)
        screen.blit(text_surf, (x, y + (i * item_height)))


def draw_battle_log(screen: pygame.Surface, log_lines: list, x: int, y: int,
                    width: int = 320, max_lines: int = 10,
                    fixed_height: int = None) -> None:
    font        = _get_font(20)
    line_height = 22
    padding     = 10

    # Hitung berapa baris yang muat
    if fixed_height is not None:
        total_height = fixed_height
        content_height = total_height - padding * 2 - 24 - 4
        max_fit = content_height // line_height
    else:
        max_fit = max_lines
        total_height = None  # dihitung setelah visible

    visible = log_lines[-max_fit:] if len(log_lines) > max_fit else log_lines

    if total_height is None:
        total_height = len(visible) * line_height + padding * 2 + 24

    box_rect = pygame.Rect(x, y - total_height, width, total_height)

    bg_surface = pygame.Surface((box_rect.width, box_rect.height), pygame.SRCALPHA)
    bg_surface.fill((0, 0, 0, 180))
    screen.blit(bg_surface, box_rect.topleft)
    pygame.draw.rect(screen, (255, 255, 255), box_rect, 1)

    title_surf = _get_font(20).render("[ Battle Log ]", True, (241, 196, 15))
    screen.blit(title_surf, (box_rect.x + padding, box_rect.y + padding - 2))

    sep_y = box_rect.y + padding + 18
    pygame.draw.line(screen, (100, 100, 100),
                     (box_rect.x + padding, sep_y),
                     (box_rect.right - padding, sep_y), 1)

    total = max(len(visible), 1)
    for i, line in enumerate(visible):
        alpha_ratio = (i + 1) / total
        gray = int(160 + 95 * alpha_ratio)

        if "MENANG" in line:
            color = (100, 255, 120)
        elif "KALAH" in line:
            color = (255, 100, 100)
        elif "TURN" in line:
            color = (150, 200, 255)
        else:
            color = (gray, gray, gray)

        display_line = line
        text_surf = font.render(display_line, True, color)
        while text_surf.get_width() > width - padding * 2 - 5 and len(display_line) > 3:
            display_line = display_line[:-1]
            text_surf = font.render(display_line + "…", True, color)
        if display_line != line:
            text_surf = font.render(display_line + "…", True, color)

        screen.blit(text_surf, (box_rect.x + padding, sep_y + 4 + i * line_height))


def draw_notification(screen: pygame.Surface, text: str, x: int, y: int) -> None:
    font      = _get_font(24)
    text_surf = font.render(text, True, (255, 255, 255))
    padding   = 14

    box_rect   = pygame.Rect(x, y, text_surf.get_width() + padding * 2,
                              text_surf.get_height() + padding * 2)
    bg_surface = pygame.Surface((box_rect.width, box_rect.height), pygame.SRCALPHA)
    bg_surface.fill((0, 0, 0, 200))
    screen.blit(bg_surface, box_rect.topleft)
    pygame.draw.rect(screen, (241, 196, 15), box_rect, 2)

    screen.blit(text_surf, (x + padding, y + padding))