"""
battle_actor.py
State machine untuk mengatur pergerakan visual karakter saat menyerang dan terkena hit:
IDLE -> MOVING_IN -> ATTACKING -> MOVING_BACK -> IDLE
        \__ HIT (Interupsi / One-shot) __/
"""

from enum import Enum, auto
import math


class ActorState(Enum):
    IDLE = auto()
    MOVING_IN = auto()
    ATTACKING = auto()
    MOVING_BACK = auto()
    HIT = auto()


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
        
        self.hit_timer = 0.0
        self.hit_duration = 0.0

        sheets = anim_set._sheets

        # 1. Idle
        if "idle" in sheets:
            self.idle_anim = "idle"
        elif "flight" in sheets:
            self.idle_anim = "flight"
        else:
            self.idle_anim = list(sheets.keys())[0] if sheets else "idle"

        # 2. Default Attack Fallback
        if "attack" in sheets:
            self.default_attack_anim = "attack"
        elif "attack1" in sheets:
            self.default_attack_anim = "attack1"
        else:
            self.default_attack_anim = list(sheets.keys())[0] if sheets else "attack"
            
        # Variabel penampung untuk menyimpan animasi serangan aktif saat ini
        self.current_attack_anim = self.default_attack_anim

        # 3. Movement (Run / Walk / Dash)
        self.move_anim = self.idle_anim
        for move_name in ["dash", "run", "walk"]:
            if move_name in sheets:
                self.move_anim = move_name
                break

        # 4. Hit (Deteksi file/animasi hit.png)
        if "hit" in sheets:
            self.hit_anim = "hit"
        elif "take_hit" in sheets:
            self.hit_anim = "take_hit"
        elif "damaged" in sheets:
            self.hit_anim = "damaged"
        else:
            self.hit_anim = None

        # Set animator awal ke idle
        if hasattr(self.character, "animator") and self.character.animator:
            self.anim_set.switch_animator(self.character.animator, self.idle_anim)

    # PERBAIKAN: Menambahkan parameter anim_name=None agar bisa diset dinamis
    def start_attack(self, target_position: tuple[float, float], on_impact, anim_name=None) -> None:
        """Memulai sekuens serangan, mengubah state ke MOVING_IN dengan koreksi jarak."""
        adjusted_target = list(target_position)
        
        if self.home_position[0] < target_position[0]:
            adjusted_target[0] -= 80.0
        else:
            adjusted_target[0] += 80.0

        self.target_position = adjusted_target
        self.on_impact = on_impact
        self.state = ActorState.MOVING_IN
        
        # PERBAIKAN: Cek apakah nama animasi yang dikirim valid/ada di asset sprite sheets
        if anim_name and anim_name in self.anim_set._sheets:
            self.current_attack_anim = anim_name
        else:
            self.current_attack_anim = self.default_attack_anim
        
        if hasattr(self.character, "animator") and self.character.animator:
            self.anim_set.switch_animator(self.character.animator, self.move_anim)

    def trigger_hit(self) -> None:
        """Memicu karakter untuk memutar animasi hit saat menerima damage."""
        if self.hit_anim and hasattr(self.character, "animator") and self.character.animator:
            self.state = ActorState.HIT
            self.hit_timer = 0.0
            
            self.anim_set.switch_animator(self.character.animator, self.hit_anim)
            
            self.character.animator.current_frame = 0
            self.character.animator.timer = 0.0
            anim_def = self.character.animator.animation
            self.hit_duration = anim_def.frame_count * anim_def.frame_duration
        else:
            pass

    def update(self, dt: float) -> None:
        """Update posisi dan transisi state machine berdasarkan dt (detik)."""
        if hasattr(self.character, "animator") and self.character.animator:
            self.character.animator.update(dt)

        if self.state == ActorState.IDLE:
            self.position = list(self.home_position)

        elif self.state == ActorState.MOVING_IN:
            self._move_towards(self.target_position, dt)
            if self._has_reached(self.target_position):
                self.position = list(self.target_position)
                self.state = ActorState.ATTACKING
                self.attack_timer = 0.0
                
                # PERBAIKAN: Memutar animasi dinamis yang sudah disimpan (bisa 'slash', 'heavy_attack', dll)
                if hasattr(self.character, "animator") and self.character.animator:
                    self.anim_set.switch_animator(self.character.animator, self.current_attack_anim)
                    anim_def = self.character.animator.animation
                    self.attack_duration = anim_def.frame_count * anim_def.frame_duration
                else:
                    self.attack_duration = 0.5

        elif self.state == ActorState.ATTACKING:
            self.attack_timer += dt
            if self.attack_timer >= self.attack_duration:
                if self.on_impact:
                    self.on_impact()
                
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

        elif self.state == ActorState.HIT:
            self.hit_timer += dt
            self._move_towards(self.home_position, dt * 0.5)
            
            if self.hit_timer >= self.hit_duration:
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