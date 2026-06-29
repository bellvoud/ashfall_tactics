"""
run_controller.py
Mengelola alur permainan (Run) roguelike.
"""

from enum import Enum, auto
import random
import pygame

from utils.save_manager import save_run, load_best_run

from models.warrior import Warrior
from models.enemies.flying_creature import FlyingCreature
from models.enemies.goblin import Goblin
from models.enemies.mushroom import Mushroom
from models.enemies.skeleton import Skeleton
from models.skills import Slash
from controllers.map_generator import get_act
from models.map_node import NodeType
from .map_generator import generate_floor
from .battle_manager import BattleManager
from .battle_actor import BattleActor
from views.map_renderer import MapRenderer
from views.battle_renderer import BattleRenderer
from views.ui import draw_hp_bar, draw_menu, draw_notification, draw_battle_log
from views.sprite_animator import AnimationSet
from views.animation_config import (
    WARRIOR_ANIMATIONS,
    WARRIOR_CELL_SIZE,
    FLYING_CREATURE_ANIMATIONS,
    FLYING_CREATURE_CELL_SIZE,
    GOBLIN_ANIMATIONS,
    GOBLIN_CELL_SIZE,
    MUSHROOM_ANIMATIONS,
    MUSHROOM_CELL_SIZE,
    SKELETON_ANIMATIONS,
    SKELETON_CELL_SIZE,
)


class RunState(Enum):
    MAIN_MENU = auto()
    MAP = auto()
    BATTLE = auto()
    GAME_OVER = auto()


class CombatState(Enum):
    DECIDING_TURN = auto()
    PLAYER_CHOOSING = auto()
    TARGET_CHOOSING = auto()
    ENEMY_DELAY = auto()
    ENEMY_ACTING = auto()
    ANIMATING = auto()
    BATTLE_OVER = auto()
    REWARD_CHOOSING = auto()


_COLOR_BG_DARK   = (15, 15, 25)
_COLOR_TITLE     = (220, 180, 80)
_COLOR_WHITE     = (230, 230, 230)
_COLOR_DIM       = (140, 140, 140)
_COLOR_HIGHLIGHT = (80, 180, 255)
_COLOR_RED_SOFT  = (200, 80, 80)

# Registry semua enemy
_ENEMY_REGISTRY = [
    ("flying_creature", "Buzzard",  FlyingCreature, FLYING_CREATURE_CELL_SIZE, FLYING_CREATURE_ANIMATIONS),
    ("goblin",          "Goblin",   Goblin,         GOBLIN_CELL_SIZE,          GOBLIN_ANIMATIONS),
    ("mushroom",        "Mushroom", Mushroom,        MUSHROOM_CELL_SIZE,        MUSHROOM_ANIMATIONS),
    ("skeleton",        "Skeleton", Skeleton,        SKELETON_CELL_SIZE,        SKELETON_ANIMATIONS),
]

# Pool upgrade stats untuk Treasure node
_TREASURE_UPGRADES = [
    {"stat": "max_hp",    "amount": 30,   "label": "Max HP +30"},
    {"stat": "max_hp",    "amount": 20,   "label": "Max HP +20"},
    {"stat": "atk",       "amount": 5,    "label": "ATK +5"},
    {"stat": "atk",       "amount": 8,    "label": "ATK +8"},
    {"stat": "defense",   "amount": 5,    "label": "DEF +5"},
    {"stat": "defense",   "amount": 8,    "label": "DEF +8"},
    {"stat": "speed",     "amount": 3,    "label": "SPD +3"},
    {"stat": "speed",     "amount": 5,    "label": "SPD +5"},
    {"stat": "crit_rate", "amount": 0.05, "label": "CRIT +5%"},
]


def _spawn_random_enemies(asset_dir: str, count: int) -> list:
    """Spawn sejumlah count musuh secara acak. Return list of (enemy, anim_set)."""
    result  = []
    chosen  = random.choices(_ENEMY_REGISTRY, k=count)
    for folder, base_name, EnemyClass, cell_size, animations in chosen:
        same_class_count = sum(1 for e, _ in result if isinstance(e, EnemyClass))
        name  = base_name if same_class_count == 0 else f"{base_name} {same_class_count + 1}"
        enemy = EnemyClass(name)

        enemy_dir = f"{asset_dir}/characters/enemies/{folder}"
        anim_set  = AnimationSet(enemy_dir, cell_size[0], cell_size[1], animations)
        idle_anim = "idle" if "idle" in animations else list(animations.keys())[0]
        enemy.animator = anim_set.get_animator(idle_anim, frame_duration=0.12)

        result.append((enemy, anim_set))
    return result


class RunController:
    """Orkestrator utama untuk navigasi roguelike dan scene combat."""

    def __init__(self, screen: pygame.Surface, asset_dir: str = "assets"):
        self.screen     = screen
        self.asset_dir  = asset_dir
        self.clock      = pygame.time.Clock()
        self.fps        = 60

        self.map_renderer    = MapRenderer(screen)
        self.battle_renderer = BattleRenderer(screen)

        self.state             = RunState.MAIN_MENU
        self.main_menu_options = ["Mulai Run Baru", "Keluar"]
        self.main_menu_index   = 0

        self.player       = None
        self.floor_number = 1
        self.floor_map    = None

        self.run_stats = {"floor_reached": 1, "enemies_defeated": 0}

        # Best run dimuat dari disk saat pertama kali dibuka
        self._best_run:    dict | None = load_best_run()
        self._is_new_best: bool        = False

        self.battle_manager  = None
        self.combat_state    = None
        self.actors          = {}
        self.active_actor    = None
        self.enemy_delay_timer = 0.0
        self.menu_options    = []
        self.chosen_skill    = None
        self.target_index    = 0

        self.reward_queue            = []
        self.reward_choices          = []
        self.current_reward_character = None

        self.notification = None

    # ------------------------------------------------------------------ #
    #  Reset                                                               #
    # ------------------------------------------------------------------ #

    def _reset_run(self) -> None:
        self.player = Warrior("Conan")
        self.player.learn_skill(Slash())
        self.floor_number = 1
        self.floor_map    = generate_floor(self.floor_number)
        self.run_stats    = {"floor_reached": 1, "enemies_defeated": 0}

        self.battle_manager  = None
        self.combat_state    = None
        self.actors          = {}
        self.active_actor    = None
        self.enemy_delay_timer = 0.0
        self.menu_options    = []
        self.selected_index  = 0
        self.reward_queue    = []
        self.reward_choices  = []
        self.current_reward_character = None
        self.notification    = None

    # ------------------------------------------------------------------ #
    #  Loop utama                                                          #
    # ------------------------------------------------------------------ #

    def run(self) -> None:
        running = True
        while running:
            dt = self.clock.tick(self.fps) / 1000.0

            if self.state == RunState.MAIN_MENU:
                running = self._handle_main_menu_events()
                self._draw_main_menu()
            elif self.state == RunState.MAP:
                running = self._handle_map_events()
                self._draw_map_screen()
            elif self.state == RunState.BATTLE:
                running = self._handle_battle_events()
                self._update_battle_logic(dt)
                if self.state == RunState.BATTLE:
                    self._draw_battle_screen()
            elif self.state == RunState.GAME_OVER:
                running = self._handle_game_over_events()
                self._draw_game_over_screen()

        pygame.quit()

    # ------------------------------------------------------------------ #
    #  Main Menu                                                           #
    # ------------------------------------------------------------------ #

    def _handle_main_menu_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_UP:
                    self.main_menu_index = (self.main_menu_index - 1) % len(self.main_menu_options)
                elif event.key == pygame.K_DOWN:
                    self.main_menu_index = (self.main_menu_index + 1) % len(self.main_menu_options)
                elif event.key == pygame.K_RETURN:
                    if self.main_menu_index == 0:
                        self._reset_run()
                        self.state = RunState.MAP
                    else:
                        return False
        return True

    def _draw_main_menu(self) -> None:
        sw, sh = self.screen.get_width(), self.screen.get_height()
        self.screen.fill(_COLOR_BG_DARK)

        font_title = pygame.font.SysFont("serif", 52, bold=True)
        font_sub   = pygame.font.SysFont("monospace", 18)
        font_menu  = pygame.font.SysFont("monospace", 26, bold=True)
        font_hint  = pygame.font.SysFont("monospace", 14)

        title_surf = font_title.render("RPG Battle Simulator", True, _COLOR_TITLE)
        sub_surf   = font_sub.render("- Roguelike Run -", True, _COLOR_DIM)
        self.screen.blit(title_surf, title_surf.get_rect(centerx=sw // 2, centery=sh // 3 - 20))
        self.screen.blit(sub_surf,   sub_surf.get_rect(centerx=sw // 2,   centery=sh // 3 + 30))

        for i, option in enumerate(self.main_menu_options):
            color  = _COLOR_HIGHLIGHT if i == self.main_menu_index else _COLOR_WHITE
            prefix = "> " if i == self.main_menu_index else "  "
            surf   = font_menu.render(prefix + option, True, color)
            self.screen.blit(surf, surf.get_rect(centerx=sw // 2, centery=sh // 2 + 20 + i * 48))

        hint = font_hint.render("Up/Down  navigasi    Enter  pilih    Esc  keluar", True, _COLOR_DIM)
        self.screen.blit(hint, hint.get_rect(centerx=sw // 2, bottom=sh - 20))

        # ---- Kotak Best Run (pojok kanan bawah) ----
        if self._best_run is not None:
            font_best_title = pygame.font.SysFont("monospace", 13, bold=True)
            font_best_val   = pygame.font.SysFont("monospace", 13)

            _COLOR_GOLD = (220, 180, 80)
            _COLOR_BOX  = (30, 30, 50)

            lines = [
                ("BEST RUN", None),
                ("Lantai",   str(self._best_run["floor_reached"])),
                ("Kills",    str(self._best_run["enemies_defeated"])),
            ]

            box_w, box_h = 180, 70
            box_x = sw - box_w - 16
            box_y = sh - box_h - 36

            # Background kotak
            box_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
            box_surf.fill((*_COLOR_BOX, 200))
            self.screen.blit(box_surf, (box_x, box_y))
            pygame.draw.rect(self.screen, _COLOR_GOLD,
                             (box_x, box_y, box_w, box_h), 1)

            # Baris judul
            title_s = font_best_title.render("🏆  BEST RUN", True, _COLOR_GOLD)
            self.screen.blit(title_s, (box_x + 8, box_y + 6))

            # Baris stats
            row_y = box_y + 26
            for label, value in lines[1:]:
                lbl_s = font_best_val.render(label, True, _COLOR_DIM)
                val_s = font_best_val.render(value, True, _COLOR_WHITE)
                self.screen.blit(lbl_s, (box_x + 8,          row_y))
                self.screen.blit(val_s, (box_x + box_w - val_s.get_width() - 8, row_y))
                row_y += 18
        # --------------------------------------------

        pygame.display.flip()

    # ------------------------------------------------------------------ #
    #  Map                                                                 #
    # ------------------------------------------------------------------ #

    def _handle_map_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.state = RunState.MAIN_MENU
                    self.main_menu_index = 0
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    clicked_node = self.map_renderer.handle_click(self.floor_map, event.pos)
                    if clicked_node:
                        self._visit_node(clicked_node)
        return True

    def _visit_node(self, node) -> None:
        self.floor_map.move_to(node)

        if node.node_type in [NodeType.BATTLE, NodeType.BOSS]:
            self._start_combat(node)
        elif node.node_type == NodeType.TREASURE:
            self._apply_treasure_upgrade(node)
        elif node.node_type == NodeType.REST:
            healed = self.player.base_stats.heal(self.player.base_stats.max_hp)
            self.notification = {
                "text": f"{self.player.name} memulihkan {healed} HP! ({self.player.base_stats.hp}/{self.player.base_stats.max_hp})",
                "until": pygame.time.get_ticks() + 2500,
            }
            node.is_completed = True

    def _apply_treasure_upgrade(self, node) -> None:
        upgrade = random.choice(_TREASURE_UPGRADES)
        stat    = upgrade["stat"]
        amount  = upgrade["amount"]
        label   = upgrade["label"]
        stats   = self.player.base_stats

        if stat == "max_hp":
            stats.max_hp += amount
            stats.hp = min(stats.hp + amount, stats.max_hp)
        elif stat == "atk":
            stats.atk += amount
        elif stat == "defense":
            stats.defense += amount
        elif stat == "speed":
            stats.speed += amount
        elif stat == "crit_rate":
            stats.crit_rate = min(1.0, stats.crit_rate + amount)

        self.notification = {
            "text": f"Harta Karun! {label} untuk {self.player.name}!",
            "until": pygame.time.get_ticks() + 3000,
        }
        node.is_completed = True

    def _draw_map_screen(self) -> None:
        self.map_renderer.draw_map(self.floor_map)

        # Label babak (Act) di pojok kiri atas
        act = get_act(self.floor_number)
        act_labels = {1: "Babak 1 — Awal Petualangan", 2: "Babak 2 — Bahaya Meningkat", 3: "Babak 3 — Neraka Penuh"}
        act_colors = {1: (120, 220, 120), 2: (220, 180, 80), 3: (220, 80, 80)}
        font_act = pygame.font.SysFont("monospace", 15, bold=True)
        act_text = f"Lantai {self.floor_number}  |  {act_labels[act]}"
        act_surf = font_act.render(act_text, True, act_colors[act])
        self.screen.blit(act_surf, (16, 14))

        if self.notification and pygame.time.get_ticks() < self.notification["until"]:
            draw_notification(self.screen, self.notification["text"],
                              80, self.screen.get_height() - 80)
        pygame.display.flip()

    # ------------------------------------------------------------------ #
    #  Battle                                                              #
    # ------------------------------------------------------------------ #

    def _start_combat(self, node) -> None:
        """Setup battle: random background + random 1-4 musuh dengan scaling per Act."""
        # Random background tiap battle
        self.battle_renderer.randomize_background()

        sw = self.screen.get_width()
        sh = self.screen.get_height()

        player_y = sh - 180
        enemy_y  = sh - 180

        # Setup player
        warrior_dir = f"{self.asset_dir}/characters/warrior"
        anim_set_w  = AnimationSet(warrior_dir, WARRIOR_CELL_SIZE[0], WARRIOR_CELL_SIZE[1], WARRIOR_ANIMATIONS)
        self.player.animator = anim_set_w.get_animator("idle", frame_duration=0.12)
        player_actor = BattleActor(self.player, (200, player_y), anim_set_w, move_speed=700.0)

        # Jumlah musuh: BOSS = 1, BATTLE = random sesuai act
        act = get_act(self.floor_number)
        if node.node_type == NodeType.BOSS:
            enemy_count = 1
        elif act == 1:
            enemy_count = random.randint(1, 2)   # Act 1: 1-2 musuh lemah
        elif act == 2:
            enemy_count = random.randint(2, 3)   # Act 2: 2-3 musuh sedang
        else:
            enemy_count = random.randint(3, 4)   # Act 3: 3-4 musuh kuat

        # Spawn musuh acak dengan stat scaling per act
        spawned  = _spawn_random_enemies(self.asset_dir, enemy_count)
        enemies  = []
        self.actors = {self.player: player_actor}

        # Terapkan stat multiplier berdasarkan act
        _STAT_SCALE = {1: 1.0, 2: 1.5, 3: 2.2}
        scale = _STAT_SCALE.get(act, 1.0)
        # Boss tambah bonus scale
        if node.node_type == NodeType.BOSS:
            scale *= 1.4

        for enemy, _ in spawned:
            if scale != 1.0:
                s = enemy.base_stats
                s.max_hp  = int(s.max_hp  * scale)
                s.hp      = s.max_hp
                s.atk     = int(s.atk     * scale)
                s.defense = int(s.defense * scale)

        # Posisi musuh: spread dari kanan ke kiri
        spacing = min(140, 420 // max(enemy_count, 1))
        base_x  = sw - 160

        for i, (enemy, anim_set_e) in enumerate(spawned):
            ex = base_x - (i * spacing)
            enemy_actor = BattleActor(enemy, (ex, enemy_y), anim_set_e, move_speed=700.0)
            self.actors[enemy] = enemy_actor
            enemies.append(enemy)

        self.battle_manager = BattleManager(party=[self.player], enemies=enemies)
        self.battle_manager.start_battle()

        self.combat_state  = CombatState.DECIDING_TURN
        self.state         = RunState.BATTLE
        self.active_actor  = None
        self.selected_index = 0

    def _handle_battle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.combat_state == CombatState.TARGET_CHOOSING:
                        self.combat_state = CombatState.PLAYER_CHOOSING
                    else:
                        return False

                elif self.combat_state == CombatState.PLAYER_CHOOSING:
                    if event.key == pygame.K_UP:
                        self.selected_index = (self.selected_index - 1) % len(self.menu_options)
                    elif event.key == pygame.K_DOWN:
                        self.selected_index = (self.selected_index + 1) % len(self.menu_options)
                    elif event.key == pygame.K_RETURN:
                        self.chosen_skill = (None if self.selected_index == 0
                                            else self.player.active_skills[self.selected_index - 1])
                        alive_enemies = [e for e in self.battle_manager.enemies if e.is_alive()]
                        if not alive_enemies:
                            return True

                        # Skill AOE (Whirlwind): langsung eksekusi, skip target choosing
                        if self.chosen_skill is not None and getattr(self.chosen_skill, "is_aoe", False):
                            aoe_targets = alive_enemies

                            def on_aoe_impact(s=self.chosen_skill, targets=aoe_targets):
                                # Eksekusi AOE ke semua musuh sekaligus
                                total_dmg = 0
                                names = []
                                for t in targets:
                                    if t.is_alive():
                                        res = s.execute(self.player, [t])
                                        total_dmg += res.get("damage", 0)
                                        names.append(t.name)
                                # Log satu baris ringkas
                                self.battle_manager._log(
                                    f"{self.player.name} [{s.name}] → {total_dmg} dmg ke {', '.join(names)}"
                                )
                                for t in targets:
                                    if not t.is_alive():
                                        self.battle_manager._log(f"  {t.name} KALAH!")

                            # Animasi serang ke musuh pertama (representatif)
                            first_target = alive_enemies[0]
                            self.actors[self.player].start_attack(
                                self.actors[first_target].home_position, on_aoe_impact)
                            self.active_actor = self.actors[self.player]
                            self.combat_state = CombatState.ANIMATING
                        else:
                            self.target_index = 0
                            self.combat_state = CombatState.TARGET_CHOOSING

                elif self.combat_state == CombatState.TARGET_CHOOSING:
                    alive_enemies = [e for e in self.battle_manager.enemies if e.is_alive()]
                    if event.key == pygame.K_UP:
                        self.target_index = (self.target_index - 1) % len(alive_enemies)
                    elif event.key == pygame.K_DOWN:
                        self.target_index = (self.target_index + 1) % len(alive_enemies)
                    elif event.key == pygame.K_RETURN:
                        target = alive_enemies[self.target_index]

                        def on_player_impact(t=target, s=self.chosen_skill):
                            self.battle_manager.execute_action(self.player, s, t)

                        self.actors[self.player].start_attack(
                            self.actors[target].home_position, on_player_impact)
                        self.active_actor = self.actors[self.player]
                        self.combat_state = CombatState.ANIMATING

                elif self.combat_state == CombatState.REWARD_CHOOSING:
                    if event.key == pygame.K_UP:
                        self.selected_index = (self.selected_index - 1) % len(self.menu_options)
                    elif event.key == pygame.K_DOWN:
                        self.selected_index = (self.selected_index + 1) % len(self.menu_options)
                    elif event.key == pygame.K_RETURN:
                        if self.selected_index < len(self.reward_choices):
                            chosen = self.reward_choices[self.selected_index]
                            self.current_reward_character.learn_skill(chosen)
                        self._start_next_reward()

        return True

    def _update_battle_logic(self, dt: float) -> None:
        if self.battle_manager is None:
            return

        for char, actor in self.actors.items():
            char.position = actor.position
        for actor in self.actors.values():
            actor.update(dt)

        current_unit = self.battle_manager.get_current_unit()

        if self.combat_state == CombatState.DECIDING_TURN:
            winner = self.battle_manager._check_winner()
            if winner is not None:
                self.combat_state = CombatState.BATTLE_OVER
            elif current_unit == self.player:
                self.menu_options  = ["Attack"] + [s.name for s in self.player.active_skills]
                self.selected_index = 0
                self.combat_state  = CombatState.PLAYER_CHOOSING
            elif current_unit is not None:
                self.enemy_delay_timer = 0.5
                self.combat_state = CombatState.ENEMY_DELAY

        elif self.combat_state == CombatState.ENEMY_DELAY:
            self.enemy_delay_timer -= dt
            if self.enemy_delay_timer <= 0.0:
                self.combat_state = CombatState.ENEMY_ACTING

        elif self.combat_state == CombatState.ENEMY_ACTING:
            skill = current_unit.active_skills[0] if current_unit.active_skills else None

            def on_enemy_impact(u=current_unit, s=skill):
                self.battle_manager.execute_action(u, s, self.player)

            self.actors[current_unit].start_attack(
                self.actors[self.player].home_position, on_enemy_impact)
            self.active_actor = self.actors[current_unit]
            self.combat_state = CombatState.ANIMATING

        elif self.combat_state == CombatState.ANIMATING:
            if self.active_actor.state == self.active_actor.state.__class__.IDLE:
                winner = self.battle_manager._check_winner()
                if winner is not None:
                    self.combat_state = CombatState.BATTLE_OVER
                else:
                    self.battle_manager.advance_turn_queue()
                    self.combat_state = CombatState.DECIDING_TURN

        elif self.combat_state == CombatState.BATTLE_OVER:
            winner = self.battle_manager._check_winner()
            self.battle_manager._log_footer(winner)

            if winner == "party":
                self.run_stats["enemies_defeated"] += len(self.battle_manager.enemies)
                self.reward_queue = list(self.battle_manager.party)
                self._start_next_reward()
            else:
                self.run_stats["floor_reached"] = self.floor_number
                self.battle_manager = None
                self.actors = {}
                # --- Simpan run & cek apakah best run baru ---
                self._is_new_best = save_run(self.run_stats)
                self._best_run    = load_best_run()
                # ---------------------------------------------
                self.state  = RunState.GAME_OVER

        elif self.combat_state == CombatState.REWARD_CHOOSING:
            pass

    def _start_next_reward(self) -> None:
        from .reward_generator import generate_skill_choices

        while self.reward_queue:
            character = self.reward_queue.pop(0)
            choices   = generate_skill_choices(character, n=3)
            if choices:
                self.current_reward_character = character
                self.reward_choices  = choices
                self.menu_options    = [s.name for s in choices] + ["Lewati"]
                self.selected_index  = 0
                self.combat_state    = CombatState.REWARD_CHOOSING
                return

        self._finalize_battle_win()

    def _finalize_battle_win(self) -> None:
        if self.floor_map.current_node:
            self.floor_map.current_node.is_completed = True

        if self.floor_map.current_node and self.floor_map.current_node.node_type == NodeType.BOSS:
            self.floor_number += 1
            self.run_stats["floor_reached"] = self.floor_number
            self.floor_map = generate_floor(self.floor_number)

        self.state          = RunState.MAP
        self.battle_manager = None
        self.actors         = {}

    def _draw_battle_screen(self) -> None:
        self.screen.fill((0, 0, 0))

        enemies = self.battle_manager.enemies
        self.battle_renderer.draw_battle([self.player], enemies)

        sw = self.screen.get_width()
        sh = self.screen.get_height()

        # HP bar player
        draw_hp_bar(self.screen, self.player, 80, 80)

        # HP bar musuh
        for i, enemy in enumerate(enemies):
            draw_hp_bar(self.screen, enemy, sw - 230, 80 + i * 50)

        # Menu aksi
        if self.combat_state == CombatState.PLAYER_CHOOSING:
            draw_menu(self.screen, self.menu_options, self.selected_index,
                    80, sh - 180)

        # Menu pilih target
        elif self.combat_state == CombatState.TARGET_CHOOSING:
            alive_enemies = [e for e in self.battle_manager.enemies if e.is_alive()]
            target_options = [e.name for e in alive_enemies]
            draw_menu(self.screen, target_options, self.target_index,
                    80, sh - 180, title="Pilih Target:")

        # Reward menu
        elif self.combat_state == CombatState.REWARD_CHOOSING:
            title = f"{self.current_reward_character.name} belajar skill baru:"
            draw_menu(self.screen, self.menu_options, self.selected_index,
                    sw // 2 - 140, sh // 2 - 60, title=title)

        # Battle log
        menu_top = sh - 190
        log_bottom = sh - 60
        fixed_log_height = log_bottom - menu_top

        menu_right_edge = 80 - 15 + 200 + 10
        log_x = menu_right_edge
        log_width = sw - log_x - 10

        draw_battle_log(
            self.screen,
            self.battle_manager.log_lines,
            x=log_x,
            y=log_bottom,
            width=log_width,
            fixed_height=fixed_log_height,
            max_lines=10,
        )

        pygame.display.flip()

    # ------------------------------------------------------------------ #
    #  Game Over                                                           #
    # ------------------------------------------------------------------ #

    def _handle_game_over_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.state = RunState.MAIN_MENU
                    self.main_menu_index = 0
        return True

    def _draw_game_over_screen(self) -> None:
        sw, sh = self.screen.get_width(), self.screen.get_height()
        self.screen.fill(_COLOR_BG_DARK)

        font_title  = pygame.font.SysFont("serif",    56, bold=True)
        font_label  = pygame.font.SysFont("monospace", 20)
        font_value  = pygame.font.SysFont("monospace", 20, bold=True)
        font_hint   = pygame.font.SysFont("monospace", 14)
        font_best   = pygame.font.SysFont("monospace", 14)
        font_banner = pygame.font.SysFont("serif",     22, bold=True)

        _COLOR_GOLD = (220, 180, 80)

        # Judul
        title_surf = font_title.render("GAME OVER", True, _COLOR_RED_SOFT)
        self.screen.blit(title_surf, title_surf.get_rect(centerx=sw // 2, centery=sh // 4))

        pygame.draw.line(self.screen, _COLOR_DIM,
                         (sw // 4, sh // 4 + 50), (sw * 3 // 4, sh // 4 + 50), 1)

        # Stats run
        stats_items = [
            ("Lantai Tercapai",  str(self.run_stats["floor_reached"])),
            ("Musuh Dikalahkan", str(self.run_stats["enemies_defeated"])),
        ]
        col_label_x = sw // 2 - 20
        col_value_x = sw // 2 + 160
        start_y     = sh // 2 - 30

        for i, (label, value) in enumerate(stats_items):
            y = start_y + i * 48
            lbl = font_label.render(label, True, _COLOR_DIM)
            val = font_value.render(value, True, _COLOR_WHITE)
            self.screen.blit(lbl, lbl.get_rect(midright=(col_value_x - 20, y)))
            self.screen.blit(val, val.get_rect(midleft=(col_value_x - 10, y)))

        # Banner NEW BEST RUN
        if self._is_new_best:
            banner = font_banner.render("★  NEW BEST RUN!  ★", True, _COLOR_GOLD)
            self.screen.blit(banner, banner.get_rect(centerx=sw // 2,
                                                      centery=start_y + len(stats_items) * 48 + 24))

        # Kotak best run
        if self._best_run is not None:
            _COLOR_BOX = (30, 30, 50)
            lines_best = [
                ("Lantai", str(self._best_run["floor_reached"])),
                ("Kills",  str(self._best_run["enemies_defeated"])),
            ]
            box_w, box_h = 180, 70
            box_x = sw - box_w - 16
            box_y = sh - box_h - 36

            box_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
            box_surf.fill((*_COLOR_BOX, 200))
            self.screen.blit(box_surf, (box_x, box_y))
            pygame.draw.rect(self.screen, _COLOR_GOLD,
                             (box_x, box_y, box_w, box_h), 1)

            title_s = font_best.render("🏆  BEST RUN", True, _COLOR_GOLD)
            self.screen.blit(title_s, (box_x + 8, box_y + 6))

            row_y = box_y + 26
            for label, value in lines_best:
                lbl_s = font_best.render(label, True, _COLOR_DIM)
                val_s = font_best.render(value, True, _COLOR_WHITE)
                self.screen.blit(lbl_s, (box_x + 8, row_y))
                self.screen.blit(val_s, (box_x + box_w - val_s.get_width() - 8, row_y))
                row_y += 18

        hint_surf = font_hint.render("Enter / Space  ->  kembali ke menu utama", True, _COLOR_DIM)
        self.screen.blit(hint_surf, hint_surf.get_rect(centerx=sw // 2, bottom=sh - 20))
        pygame.display.flip()