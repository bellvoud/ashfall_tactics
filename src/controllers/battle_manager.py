"""
battle_manager.py
Engine pertempuran turn-based. Log dikirim ke self.log_lines (untuk UI)
sekaligus print ke console.
"""

from __future__ import annotations


class BattleManager:

    def __init__(self, party: list, enemies: list):
        self.party       = party
        self.enemies     = enemies
        self.turn_count  = 0
        self.log_lines: list[str] = []   # buffer untuk draw_battle_log()

    def start_battle(self) -> None:
        self.turn_count = 1
        all_units = self.party + self.enemies
        self.turn_order = sorted(all_units, key=lambda u: u.get_effective_stats().speed, reverse=True)
        self.current_actor_idx = 0
        self._log_header()

    def get_current_unit(self):
        if not hasattr(self, "turn_order") or not self.turn_order:
            return None

        start_idx = self.current_actor_idx
        while True:
            unit = self.turn_order[self.current_actor_idx]
            if unit.is_alive():
                return unit

            self.current_actor_idx = (self.current_actor_idx + 1) % len(self.turn_order)
            if self.current_actor_idx == 0:
                self.turn_count += 1
                self._log(f"===== TURN {self.turn_count} =====")

            if self.current_actor_idx == start_idx:
                return None

    def advance_turn_queue(self) -> None:
        if not hasattr(self, "turn_order") or not self.turn_order:
            return
        self.current_actor_idx = (self.current_actor_idx + 1) % len(self.turn_order)
        if self.current_actor_idx == 0:
            self.turn_count += 1
            self._log(f"===== TURN {self.turn_count} =====")

    def execute_action(self, unit, skill, target) -> dict:
        result = {}
        if skill is None:
            atk    = unit.get_effective_stats().atk
            dmg    = target.base_stats.take_damage(atk)
            result = {"damage": dmg, "target": target.name}
            self._log(f"{unit.name} serang {target.name} → {dmg} dmg")
        else:
            result = skill.execute(unit, target)
            target_name = result.get("target", getattr(target, "name", "?"))
            self._log(f"{unit.name} [{skill.name}] → {result['damage']} dmg ke {target_name}")

        # Untuk AOE skill, target bisa list — skip HP check individual di sini
        if isinstance(target, list):
            for t in target:
                if not t.is_alive():
                    self._log(f"  {t.name} KALAH!")
                else:
                    self._log(f"  {t.name} HP: {t.base_stats.hp}/{t.base_stats.max_hp}")
        else:
            hp  = target.base_stats.hp
            mhp = target.base_stats.max_hp
            if not target.is_alive():
                self._log(f"  {target.name} KALAH!")
            else:
                self._log(f"  {target.name} HP: {hp}/{mhp}")

            if target.passive_skill is not None:
                target.passive_skill.on_take_damage(target, result["damage"])

        return result

    def run(self) -> str:
        """Versi blocking untuk test console (tidak dipakai di pygame loop)."""
        self.start_battle()
        self._log(f"===== TURN {self.turn_count} =====")
        while True:
            unit = self.get_current_unit()
            if unit is None:
                break
            target = self._pick_target(unit)
            if target:
                skill = unit.active_skills[0] if unit.active_skills else None
                self.execute_action(unit, skill, target)
            winner = self._check_winner()
            if winner:
                self._log_footer(winner)
                if winner == "party":
                    self._handle_rewards()
                return winner
            self.advance_turn_queue()
        return "draw"

    def _handle_rewards(self) -> None:
        """Versi blocking untuk console standalone (tidak dipakai di pygame)."""
        from .reward_generator import generate_skill_choices
        for character in self.party:
            choices = generate_skill_choices(character, n=3)
            if not choices:
                self._log(f"{character.name} tidak ada pilihan skill baru.")
                continue
            self._log(f"Reward untuk {character.name}:")
            for idx, skill in enumerate(choices, 1):
                self._log(f"  {idx}. {skill.name}")
            self._log(f"  {len(choices) + 1}. Lewati")
            while True:
                try:
                    val = int(input(f"Pilih (1-{len(choices) + 1}): ").strip())
                    if 1 <= val <= len(choices):
                        character.learn_skill(choices[val - 1])
                        break
                    elif val == len(choices) + 1:
                        break
                except ValueError:
                    pass

    def _pick_target(self, unit):
        targets = self.enemies if unit in self.party else self.party
        return next((t for t in targets if t.is_alive()), None)

    def _check_winner(self):
        if all(not e.is_alive() for e in self.enemies):
            return "party"
        if all(not p.is_alive() for p in self.party):
            return "enemies"
        return None

    def _log(self, msg: str) -> None:
        clean = msg.strip()
        if clean:
            print(clean)
            self.log_lines.append(clean)

    def _log_header(self) -> None:
        party_names = ", ".join(f"{u.name}(HP:{u.base_stats.max_hp})" for u in self.party)
        enemy_names = ", ".join(f"{u.name}(HP:{u.base_stats.max_hp})" for u in self.enemies)
        ordered     = sorted(self.party + self.enemies,
                             key=lambda u: u.get_effective_stats().speed, reverse=True)
        order_str   = " → ".join(f"{u.name}(SPD:{u.get_effective_stats().speed})" for u in ordered)

        self._log("BATTLE START")
        self._log(f"Party:   {party_names}")
        self._log(f"Enemies: {enemy_names}")
        self._log(f"Urutan:  {order_str}")
        self._log(f"===== TURN {self.turn_count} =====")

    def _log_footer(self, winner: str) -> None:
        if winner == "party":
            self._log("✓ PARTY MENANG!")
        else:
            self._log("✗ PARTY KALAH!")
        self._log(f"Selesai dalam {self.turn_count} turn.")