"""
run_controller.py
Mengelola alur permainan (Run) roguelike dengan batas 3 lantai.
Mendukung mekanik Potion, Cost Bar (Biru), dan sinkronisasi animasi combo khusus.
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
from views.effect_player import EffectPlayer
from views.sfx_manager   import SFXManager


class RunState(Enum):
    MAIN_MENU = auto()
    MAP = auto()
    BATTLE = auto()
    GAME_OVER = auto()
    TREASURE_MENU = auto()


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
_COLOR_PURPLE    = (180, 100, 255)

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

_EFFECT_CONFIG = {
    "warrior_attack":       ("warrior_attack",        64,  64, 2.0, 2), 
    "warrior_slash":        ("warrior_slash",         64,  64, 2.0, 0),
    "warrior_heavy_attack": ("warrior_heavy_attack",  64,  64, 2.0, 0),
    "warrior_whirlwind":    ("warrior_whirlwind",     64,  64, 2.5, 0),
    "warrior_heal":         ("warrior_heal",          64,  64, 2.0, 0),
    "goblin_attack":        ("goblin_attack",         64,  64, 2.0, 0),
    "skeleton_attack":      ("skeleton_attack",       64,  64, 2.0, 0),
    "mushroom_attack":      ("mushroom_attack",       64,  64, 2.0, 0),
    "mushroom_skill":       ("mushroom_skill",        64,  64, 2.0, 0),
    "flying_creature_peck": ("flying_creature_peck",  64,  64, 2.0, 0),
}


def _resolve_effect_key(attacker, skill) -> str | None:
    skill_name = skill.name.lower() if skill is not None else None

    if isinstance(attacker, Warrior):
        if skill_name is None:
            return "warrior_attack"
        if "slash" in skill_name:
            return "warrior_slash"
        if "heavy" in skill_name:
            return "warrior_heavy_attack"
        if "whirlwind" in skill_name:
            return "warrior_whirlwind"
        if "heal" in skill_name:
            return "warrior_heal"
        return "warrior_attack"

    if isinstance(attacker, Goblin):
        return "goblin_attack"
    if isinstance(attacker, Skeleton):
        return "skeleton_attack"
    if isinstance(attacker, Mushroom):
        if skill_name is not None and "spore" in skill_name:
            return "mushroom_skill"
        return "mushroom_attack"
    if isinstance(attacker, FlyingCreature):
        return "flying_creature_peck"

    return None


def _spawn_random_enemies(asset_dir: str, count: int) -> list:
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

        self.map_renderer = MapRenderer(screen)
        self.battle_renderer = BattleRenderer(screen)

        self.state             = RunState.MAIN_MENU
        self.main_menu_options = ["Mulai Run Baru", "Keluar"]
        self.main_menu_index   = 0

        self.player       = None
        self.floor_number = 1
        self.floor_map    = None

        self.run_stats = {"floor_reached": 1, "enemies_defeated": 0}
        self._best_run    = load_best_run()
        self._is_new_best = False

        self.battle_manager  = None
        self.combat_state    = None
        self.actors          = {}
        self.active_actor    = None
        self.enemy_delay_timer = 0.0
        self.menu_options    = []
        self.chosen_skill    = None
        self.target_index    = 0
        self.selected_index  = 0

        self.reward_queue            = []
        self.reward_choices          = []
        self.current_reward_character = None

        self.effect_player = EffectPlayer(asset_dir)
        self.sfx           = SFXManager(asset_dir)
        self.notification  = None

        self._current_bgm = None
        self._play_bgm("title")

    def _play_bgm(self, name: str) -> None:
        if self._current_bgm == name:
            return
        self._current_bgm = name
        path = f"{self.asset_dir}/bgm/{name}.wav"
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)

    def _reset_run(self) -> None:
        self.player = Warrior("Knight")
        self.player.learn_skill(Slash())
        
        self.player.potions = 2
        self.player.max_cost = 100
        self.player.current_cost = 100 
        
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
        self._current_bgm    = None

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
            elif self.state == RunState.TREASURE_MENU:
                running = self._handle_treasure_menu_events()
                self._draw_treasure_menu_screen()
            elif self.state == RunState.GAME_OVER:
                running = self._handle_game_over_events()
                self._draw_game_over_screen()

        pygame.quit()

    def _play_effect_and_sfx(self, effect_key: str, x: int, y: int) -> None:
        if effect_key in _EFFECT_CONFIG:
            name, fw, fh, scale, row_index = _EFFECT_CONFIG[effect_key]
            self.effect_player.play(name, x, y, fw, fh, scale=scale, row=row_index)
        self.sfx.play(effect_key)

    def _play_attack_effect(self, attacker, skill, target_pos: tuple) -> None:
        effect_key = _resolve_effect_key(attacker, skill)
        if effect_key is not None:
            x = int(target_pos[0])
            y = int(target_pos[1]) - 60
            self._play_effect_and_sfx(effect_key, x, y)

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
                        self._play_bgm("explore")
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

        title_surf = font_title.render("Ashfall Tactics", True, _COLOR_TITLE)
        sub_surf   = font_sub.render("- Simple Roguelike Run -", True, _COLOR_DIM)
        self.screen.blit(title_surf, title_surf.get_rect(centerx=sw // 2, centery=sh // 3 - 20))
        self.screen.blit(sub_surf,   sub_surf.get_rect(centerx=sw // 2,   centery=sh // 3 + 30))

        for i, option in enumerate(self.main_menu_options):
            color  = _COLOR_HIGHLIGHT if i == self.main_menu_index else _COLOR_WHITE
            prefix = "> " if i == self.main_menu_index else "  "
            surf   = font_menu.render(prefix + option, True, color)
            self.screen.blit(surf, surf.get_rect(centerx=sw // 2, centery=sh // 2 + 20 + i * 48))

        hint = font_hint.render("Up/Down  navigation    Enter  select    Esc  exit", True, _COLOR_DIM)
        self.screen.blit(hint, hint.get_rect(centerx=sw // 2, bottom=sh - 20))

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

            box_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
            box_surf.fill((*_COLOR_BOX, 200))
            self.screen.blit(box_surf, (box_x, box_y))
            pygame.draw.rect(self.screen, _COLOR_GOLD, (box_x, box_y, box_w, box_h), 1)

            title_s = font_best_title.render("BEST RUN", True, _COLOR_GOLD)
            self.screen.blit(title_s, (box_x + 8, box_y + 6))

            row_y = box_y + 26
            for label, value in lines[1:]:
                lbl_s = font_best_val.render(label, True, _COLOR_DIM)
                val_s = font_best_val.render(value, True, _COLOR_WHITE)
                self.screen.blit(lbl_s, (box_x + 8,          row_y))
                self.screen.blit(val_s, (box_x + box_w - val_s.get_width() - 8, row_y))
                row_y += 18

        pygame.display.flip()

    def _handle_map_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.state = RunState.MAIN_MENU
                    self.main_menu_index = 0
                    self._play_bgm("title")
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
            potion_reward = {"type": "potion", "amount": 1, "label": "Dapatkan +1 Potion"}
            stats_pool = _TREASURE_UPGRADES
            
            all_possible_rewards = [potion_reward] + [{"type": "stat", **upg} for upg in stats_pool]
            self.treasure_choices = random.sample(all_possible_rewards, k=3)
            
            self.menu_options = [choice["label"] for choice in self.treasure_choices]
            self.selected_index = 0
            
            self.state = RunState.TREASURE_MENU
            
        elif node.node_type == NodeType.REST:
            healed = self.player.base_stats.heal(self.player.base_stats.max_hp)
            self.notification = {
                "text": f"{self.player.name} healed {healed} HP! ({self.player.base_stats.hp}/{self.player.base_stats.max_hp})",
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
            "text": f"Treasure! {label} for {self.player.name}!",
            "until": pygame.time.get_ticks() + 3000,
        }
        node.is_completed = True

    def _draw_map_screen(self) -> None:
        self.map_renderer.draw_map(self.floor_map)
        
        font_act = pygame.font.SysFont("monospace", 16, bold=True)
        act_text = f"Floor {self.floor_number} / 3"
        
        floor_colors = {1: (120, 220, 120), 2: (220, 180, 80), 3: (220, 80, 80)}
        text_color = floor_colors.get(self.floor_number, (230, 230, 230))
        
        act_surf = font_act.render(act_text, True, text_color)
        
        sw = self.screen.get_width()
        sh = self.screen.get_height()
        act_rect = act_surf.get_rect(centerx=sw // 2, bottom=sh - 20)
        self.screen.blit(act_surf, act_rect)

        if self.notification and pygame.time.get_ticks() < self.notification["until"]:
            draw_notification(self.screen, self.notification["text"], 80, self.screen.get_height() - 80)
        pygame.display.flip()

    def _start_combat(self, node) -> None:
        self.battle_renderer.randomize_background()
        sw = self.screen.get_width()
        sh = self.screen.get_height()

        player_y = sh - 180
        enemy_y  = sh - 180

        warrior_dir = f"{self.asset_dir}/characters/warrior"
        anim_set_w  = AnimationSet(warrior_dir, WARRIOR_CELL_SIZE[0], WARRIOR_CELL_SIZE[1], WARRIOR_ANIMATIONS)
        self.player.animator = anim_set_w.get_animator("idle", frame_duration=0.12)
        player_actor = BattleActor(self.player, (200, player_y), anim_set_w, move_speed=700.0)

        if node.node_type == NodeType.BOSS:
            enemy_count = 1
        elif self.floor_number == 1:
            enemy_count = random.randint(1, 2)
        elif self.floor_number == 2:
            enemy_count = random.randint(2, 3)
        else:
            enemy_count = random.randint(3, 4)

        spawned  = _spawn_random_enemies(self.asset_dir, enemy_count)
        enemies  = []
        self.actors = {self.player: player_actor}

        _FLOOR_SCALE = {1: 1.0, 2: 1.6, 3: 2.4}
        scale = _FLOOR_SCALE.get(self.floor_number, 1.0)
        
        if node.node_type == NodeType.BOSS:
            scale *= 1.3

        for enemy, _ in spawned:
            if scale != 1.0:
                s = enemy.base_stats
                s.max_hp  = int(s.max_hp  * scale)
                s.hp      = s.max_hp
                s.atk     = int(s.atk     * scale)
                s.defense = int(s.defense * scale)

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
        self.active_actor  = None
        self.selected_index = 0

        if node.node_type == NodeType.BOSS:
            self._play_bgm("boss")
        else:
            self._play_bgm("battle")

        self.state = RunState.BATTLE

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
                        if self.selected_index == 0:
                            self.chosen_skill = None
                        elif self.selected_index == len(self.menu_options) - 1:
                            if self.player.potions > 0:
                                self.player.potions -= 1
                                
                                # PERBAIKAN: Mengubah pemulihan potion dari 40% Max HP ke nilai flat 50 HP
                                healed = self.player.base_stats.heal(50)
                                
                                self.battle_manager._log(f"{self.player.name} used Potion! (+{healed} HP)")
                                self._play_effect_and_sfx("warrior_heal", int(self.actors[self.player].position[0]), int(self.actors[self.player].position[1]) - 60)
                                self.battle_manager.advance_turn_queue()
                                self.combat_state = CombatState.DECIDING_TURN
                            else:
                                self.battle_manager._log("No potions left!")
                            return True
                        else:
                            skill = self.player.active_skills[self.selected_index - 1]
                            
                            # PERBAIKAN: Membaca biaya cost dinamis langsung dari properti file skill (.cost)
                            cost = getattr(skill, "cost", 0)
                            
                            if self.player.current_cost < cost:
                                self.battle_manager._log(f"Not enough Cost! (Requires {cost})")
                                return True
                            
                            self.chosen_skill = skill

                        alive_enemies = [e for e in self.battle_manager.enemies if e.is_alive()]
                        if not alive_enemies:
                            return True

                        # LOGIKA UNTUK SERANGAN AOE
                        if self.chosen_skill is not None and getattr(self.chosen_skill, "is_aoe", False):
                            aoe_targets  = alive_enemies
                            chosen_skill = self.chosen_skill
                            first_target = aoe_targets[0]
                            target_pos   = self.actors[first_target].home_position

                            self.player.current_cost -= cost

                            def on_aoe_impact(s=chosen_skill, targets=aoe_targets, pos=target_pos):
                                self._play_attack_effect(self.player, s, pos)
                                total_dmg = 0
                                names = []
                                for t in targets:
                                    if t.is_alive():
                                        res = s.execute(self.player, [t])
                                        total_dmg += res.get("damage", 0)
                                        names.append(t.name)
                                        if t in self.actors:
                                            self.actors[t].trigger_hit()

                                self.battle_manager._log(f"{self.player.name} [{s.name}] > {total_dmg} dmg to {', '.join(names)}")
                                for t in targets:
                                    if not t.is_alive():
                                        self.battle_manager._log(f"  {t.name} DEFEATED!")

                            # Penentuan nama animasi untuk AOE
                            chosen_anim = "attack1"
                            if "slash" in chosen_skill.name.lower():
                                chosen_anim = "slash"
                            elif "heavy" in chosen_skill.name.lower():
                                chosen_anim = "heavy_attack"

                            # Kirim parameter anim_name ke start_attack
                            self.actors[self.player].start_attack(target_pos, on_aoe_impact, anim_name=chosen_anim)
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
                        target       = alive_enemies[self.target_index]
                        target_pos   = self.actors[target].home_position
                        chosen_skill = self.chosen_skill

                        if chosen_skill is None:
                            self.player.current_cost = min(self.player.max_cost, self.player.current_cost + 10)
                        else:
                            # PERBAIKAN: Membaca biaya cost dinamis langsung dari properti file skill (.cost)
                            cost = getattr(chosen_skill, "cost", 0)
                            self.player.current_cost -= cost

                        def on_player_impact(t=target, s=chosen_skill, pos=target_pos):
                            self._play_attack_effect(self.player, s, pos)
                            self.battle_manager.execute_action(self.player, s, t)
                            if t in self.actors:
                                self.actors[t].trigger_hit()

                        # SINKRONISASI PARAMETER ANIMASI DINAMIS (Memanggil AttackCombo.png)
                        chosen_anim = "attack1"
                        if chosen_skill is not None:
                            if "slash" in chosen_skill.name.lower():
                                chosen_anim = "slash"
                            elif "heavy" in chosen_skill.name.lower():
                                chosen_anim = "heavy_attack"

                        # Kirim 'chosen_anim' sebagai parameter khusus ke BattleActor
                        self.actors[self.player].start_attack(target_pos, on_player_impact, anim_name=chosen_anim)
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

        self.effect_player.update(dt)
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
                # PERBAIKAN: Menampilkan cost bar menu dinamis menggunakan s.cost
                self.menu_options  = ["Attack"] + [f"{s.name} ({getattr(s, 'cost', 0)} C)" for s in self.player.active_skills] + [f"Use Potion ({self.player.potions} left)"]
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
            skill      = current_unit.active_skills[0] if current_unit.active_skills else None
            target_pos = self.actors[self.player].home_position

            def on_enemy_impact(u=current_unit, s=skill, pos=target_pos):
                self._play_attack_effect(u, s, pos)
                self.battle_manager.execute_action(u, s, self.player)
                if self.player in self.actors:
                    self.actors[self.player].trigger_hit()

            self.actors[current_unit].start_attack(target_pos, on_enemy_impact)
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
                self._play_bgm("win")
                self.run_stats["enemies_defeated"] += len(self.battle_manager.enemies)
                self.reward_queue = list(self.battle_manager.party)
                self._start_next_reward()
            else:
                self._play_bgm("lose")
                self.run_stats["floor_reached"] = self.floor_number
                self.battle_manager = None
                self.actors = {}
                self._is_new_best = save_run(self.run_stats)
                self._best_run    = load_best_run()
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
                self.menu_options    = [s.name for s in choices] + ["Skip"]
                self.selected_index  = 0
                self.combat_state    = CombatState.REWARD_CHOOSING
                return
        self._finalize_battle_win()

    def _finalize_battle_win(self) -> None:
        if self.floor_map.current_node:
            self.floor_map.current_node.is_completed = True
            
        if self.floor_map.current_node and self.floor_map.current_node.node_type == NodeType.BOSS:
            if self.floor_number >= 3:
                self.run_stats["floor_reached"] = 3
                self.battle_manager = None
                self.actors = {}
                self._is_new_best = save_run(self.run_stats)
                self._best_run    = load_best_run()
                self.state  = RunState.GAME_OVER
                return
            else:
                self.floor_number += 1
                self.player.max_cost += 50
                self.player.current_cost = self.player.max_cost
                
                self.run_stats["floor_reached"] = self.floor_number
                self.floor_map = generate_floor(self.floor_number)

        self._play_bgm("explore")
        self.state          = RunState.MAP
        self.battle_manager = None
        self.actors         = {}

    def _draw_battle_screen(self) -> None:
        self.screen.fill((0, 0, 0))
        sw = self.screen.get_width()
        sh = self.screen.get_height()

        # --- JIKA SEDANG MEMILIH HADIAH KOTAK HARTA KARUN ---
        if self.combat_state == CombatState.REWARD_CHOOSING:
            # SINKRONISASI: Menggunakan self.battle_renderer.background sesuai file battle_renderer.py Anda
            if hasattr(self.battle_renderer, "background") and self.battle_renderer.background:
                self.screen.blit(self.battle_renderer.background, (0, 0))
            else:
                self.screen.fill(_COLOR_BG_DARK)
                
            # Tampilkan menu pilihan Treasure secara estetis di tengah layar
            title = "Pilih Hadiah Kotak Harta Karun:"
            draw_menu(self.screen, self.menu_options, self.selected_index, sw // 2 - 140, sh // 2 - 60, title=title)
            pygame.display.flip()
            return  # Langsung keluar fungsi agar tidak terjadi crash 'NoneType' objek battle_manager

        # --- LOGIKA DRAW UNTUK BATTLE NORMAL (TETAP SAMA) ---
        enemies = self.battle_manager.enemies
        self.battle_renderer.draw_battle([self.player], enemies)
        self.effect_player.draw(self.screen)

        draw_hp_bar(self.screen, self.player, 80, 80)

        # --- Render Cost Bar (Biru) ---
        cost_bar_x = 80
        cost_bar_y = 115  
        cost_bar_width = 200
        cost_bar_height = 12
        
        cost_pct = max(0.0, min(1.0, self.player.current_cost / self.player.max_cost))
        fill_width = int(cost_bar_width * cost_pct)
        
        COLOR_BLUE = (0, 100, 255)
        COLOR_BG = (40, 40, 40)
        COLOR_BORDER = (100, 100, 100)
        
        pygame.draw.rect(self.screen, COLOR_BG, (cost_bar_x, cost_bar_y, cost_bar_width, cost_bar_height))
        if fill_width > 0:
            pygame.draw.rect(self.screen, COLOR_BLUE, (cost_bar_x, cost_bar_y, fill_width, cost_bar_height))
        pygame.draw.rect(self.screen, COLOR_BORDER, (cost_bar_x, cost_bar_y, cost_bar_width, cost_bar_height), 1)

        font_cost = pygame.font.SysFont("monospace", 13, bold=True)
        cost_text = f"Cost: {self.player.current_cost}/{self.player.max_cost}"
        cost_surf = font_cost.render(cost_text, True, (100, 180, 255))
        self.screen.blit(cost_surf, (cost_bar_x, cost_bar_y + 16))

        for i, enemy in enumerate(enemies):
            draw_hp_bar(self.screen, enemy, sw - 230, 80 + i * 50)

        if self.combat_state == CombatState.PLAYER_CHOOSING:
            draw_menu(self.screen, self.menu_options, self.selected_index, 80, sh - 180)
        elif self.combat_state == CombatState.TARGET_CHOOSING:
            alive_enemies  = [e for e in self.battle_manager.enemies if e.is_alive()]
            target_options = [e.name for e in alive_enemies]
            draw_menu(self.screen, target_options, self.target_index, 80, sh - 180, title="Select Target:")
        elif self.combat_state == CombatState.REWARD_CHOOSING:
            title = f"{self.current_reward_character.name} learns a new skill:"
            draw_menu(self.screen, self.menu_options, self.selected_index, sw // 2 - 140, sh // 2 - 60, title=title)

        menu_top         = sh - 190
        log_bottom       = sh - 60
        fixed_log_height = log_bottom - menu_top
        menu_right_edge  = 80 - 15 + 200 + 10
        log_x            = menu_right_edge
        log_width        = sw - log_x - 10

        draw_battle_log(self.screen, self.battle_manager.log_lines, x=log_x, y=log_bottom, width=log_width, fixed_height=fixed_log_height, max_lines=10)
        pygame.display.flip()

    def _handle_treasure_menu_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.selected_index = (self.selected_index - 1) % len(self.menu_options)
                elif event.key == pygame.K_DOWN:
                    self.selected_index = (self.selected_index + 1) % len(self.menu_options)
                elif event.key == pygame.K_RETURN:
                    # Ambil hadiah yang dipilih pemain
                    chosen_reward = self.treasure_choices[self.selected_index]
                    
                    if chosen_reward["type"] == "potion":
                        self.player.potions += chosen_reward["amount"]
                        text_notif = f"Mendapatkan +{chosen_reward['amount']} Potion!"
                    else:
                        stat = chosen_reward["stat"]
                        amount = chosen_reward["amount"]
                        stats = self.player.base_stats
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
                        text_notif = f"Upgrade Berhasil: {chosen_reward['label']}!"

                    # Munculkan pop-up notifikasi teks di layar map
                    self.notification = {
                        "text": text_notif,
                        "until": pygame.time.get_ticks() + 3000,
                    }
                    
                    # Tandai node telah selesai, lalu kembalikan state ke MAP normal
                    if self.floor_map.current_node:
                        self.floor_map.current_node.is_completed = True
                    self.state = RunState.MAP
        return True

    def _draw_treasure_menu_screen(self) -> None:
        # 1. Tetap gambar map di background agar tidak blank hitam
        self.map_renderer.draw_map(self.floor_map)
        
        # 2. Gambar menu pilihan pop-up tepat di tengah layar map
        sw = self.screen.get_width()
        sh = self.screen.get_height()
        title = "Buka Peti Emas! Pilih Hadiah Anda:"
        
        draw_menu(self.screen, self.menu_options, self.selected_index, sw // 2 - 160, sh // 2 - 50, title=title)
        pygame.display.flip()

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
                    self._play_bgm("title")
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

        if self.player.is_alive():
            title_text = "RUN COMPLETED (VICTORY!)"
            title_color = (120, 220, 120)
        else:
            title_text = "GAME OVER"
            title_color = _COLOR_RED_SOFT

        title_surf = font_title.render(title_text, True, title_color)
        self.screen.blit(title_surf, title_surf.get_rect(centerx=sw // 2, centery=sh // 4))

        pygame.draw.line(self.screen, _COLOR_DIM, (sw // 4, sh // 4 + 50), (sw * 3 // 4, sh // 4 + 50), 1)

        stats_items = [
            ("Max Floor",  str(self.run_stats["floor_reached"])),
            ("Enemies Defeated", str(self.run_stats["enemies_defeated"])),
        ]
        col_value_x = sw // 2 + 160
        start_y     = sh // 2 - 30

        for i, (label, value) in enumerate(stats_items):
            y = start_y + i * 48
            lbl = font_label.render(label, True, _COLOR_DIM)
            val = font_value.render(value, True, _COLOR_WHITE)
            self.screen.blit(lbl, lbl.get_rect(midright=(col_value_x - 20, y)))
            self.screen.blit(val, val.get_rect(midleft=(col_value_x - 10, y)))

        if self._is_new_best:
            banner = font_banner.render("* NEW BEST RUN! *", True, _COLOR_GOLD)
            self.screen.blit(banner, banner.get_rect(centerx=sw // 2, centery=start_y + len(stats_items) * 48 + 24))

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
            pygame.draw.rect(self.screen, _COLOR_GOLD, (box_x, box_y, box_w, box_h), 1)

            title_s = font_best.render("BEST RUN", True, _COLOR_GOLD)
            self.screen.blit(title_s, (box_x + 8, box_y + 6))

            row_y = box_y + 26
            for label, value in lines_best:
                lbl_s = font_best.render(label, True, _COLOR_DIM)
                val_s = font_best.render(value, True, _COLOR_WHITE)
                self.screen.blit(lbl_s, (box_x + 8, row_y))
                self.screen.blit(val_s, (box_x + box_w - val_s.get_width() - 8, row_y))
                row_y += 18

        hint_surf = font_hint.render("Enter / Space  ->  Main Menu", True, _COLOR_DIM)
        self.screen.blit(hint_surf, hint_surf.get_rect(centerx=sw // 2, bottom=sh - 20))
        pygame.display.flip()