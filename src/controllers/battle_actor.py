"""
battle_actor.py
State machine untuk mengatur pergerakan visual karakter saat menyerang:
IDLE -> MOVING_IN -> ATTACKING -> MOVING_BACK -> IDLE
"""

from enum import Enum, auto
import math


class ActorState(Enum):
    IDLE = auto()
    MOVING_IN = auto()
    ATTACKING = auto()
    MOVING_BACK = auto()


class BattleActor:
    """
    Mengontrol representasi visual dari Karakter selama pertempuran,
    termasuk posisi di layar, state machine pergerakan, dan pergantian animasi.
    """

    def __init__(self, character, home_position: tuple[float, float], anim_set, move_speed: float = 600.0):
        self.character = character
        self.home_position = list(home_position)
        self.position = list(home_position)
        self.anim_set = anim_set
        self.move_speed = move_speed
        self.state = ActorState.IDLE

        self.target_position = None
        self.on_impact = None
        self.attack_timer = 0.0
        self.attack_duration = 0.0

        # Deteksi otomatis nama animasi untuk idle, walk/run/dash, dan attack
        # dari sheets yang tersedia di anim_set
        sheets = anim_set._sheets

        # 1. Idle
        if "idle" in sheets:
            self.idle_anim = "idle"
        elif "flight" in sheets:
            self.idle_anim = "flight"
        else:
            self.idle_anim = list(sheets.keys())[0] if sheets else "idle"

        # 2. Attack
        if "attack" in sheets:
            self.attack_anim = "attack"
        elif "attack1" in sheets:
            self.attack_anim = "attack1"
        else:
            self.attack_anim = list(sheets.keys())[0] if sheets else "attack"

        # 3. Movement (Run / Walk / Dash)
        self.move_anim = self.idle_anim
        for move_name in ["dash", "run", "walk"]:
            if move_name in sheets:
                self.move_anim = move_name
                break

        # Set animator awal ke idle
        if hasattr(self.character, "animator") and self.character.animator:
            self.anim_set.switch_animator(self.character.animator, self.idle_anim)

    def start_attack(self, target_position: tuple[float, float], on_impact) -> None:
        """Memulai sekuens serangan, mengubah state ke MOVING_IN."""
        self.target_position = list(target_position)
        self.on_impact = on_impact
        self.state = ActorState.MOVING_IN
        
        if hasattr(self.character, "animator") and self.character.animator:
            self.anim_set.switch_animator(self.character.animator, self.move_anim)

    def update(self, dt: float) -> None:
        """Update posisi dan transisi state machine berdasarkan dt (detik)."""
        # Update sprite animator bawaan karakter jika ada
        if hasattr(self.character, "animator") and self.character.animator:
            self.character.animator.update(dt)

        if self.state == ActorState.IDLE:
            # Tetap di posisi home
            self.position = list(self.home_position)

        elif self.state == ActorState.MOVING_IN:
            self._move_towards(self.target_position, dt)
            if self._has_reached(self.target_position):
                self.position = list(self.target_position)
                self.state = ActorState.ATTACKING
                self.attack_timer = 0.0
                
                # Hitung durasi animasi attack
                if hasattr(self.character, "animator") and self.character.animator:
                    self.anim_set.switch_animator(self.character.animator, self.attack_anim)
                    anim_def = self.character.animator.animation
                    self.attack_duration = anim_def.frame_count * anim_def.frame_duration
                else:
                    self.attack_duration = 0.5  # fallback default duration

        elif self.state == ActorState.ATTACKING:
            self.attack_timer += dt
            if self.attack_timer >= self.attack_duration:
                # Panggil callback impact untuk trigger damage di BattleManager
                if self.on_impact:
                    self.on_impact()
                
                # Mulai bergerak kembali ke home
                self.state = ActorState.MOVING_BACK
                if hasattr(self.character, "animator") and self.character.animator:
                    self.anim_set.switch_animator(self.character.animator, self.move_anim)

        elif self.state == ActorState.MOVING_BACK:
            self._move_towards(self.home_position, dt)
            if self._has_reached(self.home_position):
                self.position = list(self.home_position)
                self.state = ActorState.IDLE
                if hasattr(self.character, "animator") and self.character.animator:
                    self.anim_set.switch_animator(self.character.animator, self.idle_anim)

    def _move_towards(self, target: list[float, float], dt: float) -> None:
        """Menggerakkan posisi saat ini mendekati target berdasarkan move_speed."""
        dx = target[0] - self.position[0]
        dy = target[1] - self.position[1]
        distance = math.hypot(dx, dy)
        
        if distance == 0:
            return

        step = self.move_speed * dt
        if step >= distance:
            self.position = list(target)
        else:
            self.position[0] += (dx / distance) * step
            self.position[1] += (dy / distance) * step

    def _has_reached(self, target: list[float, float], tolerance: float = 1.0) -> bool:
        """Mengecek apakah posisi saat ini sudah sampai ke target dengan toleransi tertentu."""
        return math.hypot(target[0] - self.position[0], target[1] - self.position[1]) < tolerance
