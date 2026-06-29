# Planning: RPG Battle Simulator (Roguelike) - OOP Capstone

Dokumen ini berisi roadmap pengembangan yang sudah dipecah jadi task-task kecil.
**Kerjakan satu task per sesi/per prompt ke AI agent.** Jangan lompat ke task
berikutnya sebelum task sebelumnya selesai dan acceptance criteria terpenuhi.

---

## Status Saat Ini (Sudah Selesai)

- [x] Struktur folder project (`src/models`, `src/views`, `src/controllers`, `assets/`)
- [x] `models/stats.py` - class `Stats` (HP, ATK, DEF, SPD, crit_rate) + `clone_with_bonus()`
- [x] `models/skill.py` - abstract class `Skill` (aktif) dan `PassiveSkill` (hook event)
- [x] `models/item.py` - abstract class `Item`, `Equipment`, `Consumable`
- [x] `models/character.py` - abstract class `Character` (composition Stats+Equipment+Skill)
- [x] `views/sprite_animator.py` - `SpriteSheet` + `SpriteAnimator` (sudah tervalidasi, animasi jalan)
- [x] `views/animation_config.py` - mapping baris sprite sheet ke nama animasi
- [x] `main.py` - demo sprite viewer (ganti animasi pakai tombol 1-7)
- [x] Asset pertama (`Soldier.png`) sudah masuk, beberapa animasi sudah diverifikasi manual
- [x] Sprite musuh (terpisah dari Soldier.png) sudah didapat, belum dianalisis grid-nya
- [x] **Keputusan scope:** project fokus 1 karakter pemain saja (`Warrior`), Mage/Archer di-skip (lihat Task 5.1)

**Catatan penting untuk AI agent:** `Character`, `Skill`, `PassiveSkill`, `Item` di atas
masih ABSTRACT/skeleton. Belum ada satupun subclass konkret. Belum ada battle logic
yang benar-benar jalan. Belum ada koneksi antara model (logic) dan view (pygame).

**Bugfix (setelah Task 5.1b):** `controllers/run_controller.py`, `controllers/map_generator.py`,
dan `views/map_renderer.py` sebelumnya pakai relative import `from ..models...`/`from ..views...`
yang gagal saat `main.py` dijalankan sebagai script (`python src\main.py`) karena `controllers`
dan `views` ke-load sebagai top-level package, bukan subpackage — `..` jadi nggak punya parent
buat di-tuju. Sudah diperbaiki jadi absolute import (`from models...`, `from views...`).
Sudah ditest end-to-end (map screen & battle screen render dengan benar, lihat screenshot).
**Aturan ke depan:** dalam package yang sama (misal antar file di `models/`) relative import
aman dipakai; tapi kalau lintas top-level package (`controllers` ke `models`/`views`, dst),
WAJIB pakai absolute import (`from models.x import Y`), jangan `from ..models.x import Y`.

**UI/UX fixes (setelah testing manual oleh user):**
1. Sprite kelihatan kekecilan di layar -> ditambah `SPRITE_SCALE = 2.5` di `battle_renderer.py`,
   di-scale pakai `pygame.transform.scale()` sebelum di-blit. Boleh di-tuning lagi kalau masih
   kurang pas.
2. Reward skill pasca-battle dulunya pakai `input()` Python biasa di `battle_manager._handle_rewards()`
   -> ini NGE-BLOCK loop pygame (window kelihatan freeze, harus pindah ke terminal buat ketik).
   Sudah diganti total: `run_controller.py` punya `CombatState.REWARD_CHOOSING` baru,
   `_start_next_reward()` & `_finalize_battle_win()` generate pilihan lewat `reward_generator`
   langsung dan render pakai `draw_menu()` (sama seperti menu Attack/Skill), navigasi
   Up/Down/Enter di window game itu sendiri. `battle_manager._handle_rewards()` LAMA dibiarkan
   ada (tidak dihapus) untuk kompatibilitas kalau ada yang test BattleManager standalone tanpa
   pygame, tapi TIDAK dipanggil lagi dari `run_controller.py`.
3. Rest node sekarang nampilin notifikasi UI (bukan cuma `print` ke console) lewat
   `draw_notification()` baru di `ui.py`, muncul di map screen selama ~2.5 detik berisi
   jumlah HP yang dipulihkan.
**Belum dikerjakan:** Treasure node masih placeholder (auto-complete tanpa efek nyata),
belum ada notifikasi UI untuknya juga -- di luar scope perbaikan kali ini.

---

## Aturan Umum untuk Setiap Task

1. Setiap task **hanya mengerjakan file/concern yang disebutkan**. Jangan membuat
   file lain di luar yang diminta, walau "kelihatan perlu" - tulis catatan/TODO saja.
2. Jangan mengubah file dari task sebelumnya kecuali task ini secara eksplisit
   bilang harus mengubahnya.
3. Setiap task harus bisa diverifikasi (dijalankan/ditest) sebelum lanjut ke task berikutnya.
4. Kalau task butuh asumsi (misal angka damage, nama skill), pakai placeholder yang masuk
   akal dan tulis sebagai komentar `# TODO: tuning`, jangan berhenti untuk bertanya.

---

## Fase 1 - Core Battle Domain (Console Only, Tanpa Visual)

### Task 1.1 - Subclass Character pertama: `Warrior`
**File:** `src/models/warrior.py` (baru)
**Lakukan:** Buat class `Warrior(Character)` dengan base stats konkret (HP tinggi,
DEF tinggi, ATK & SPD sedang). Constructor cukup terima `name`, panggil `super().__init__()`
dengan `Stats` dan `passive_skill=None` untuk sementara (diisi di Task 1.3).
**Catatan asset:** Asset visual sudah siap (`assets/characters/warrior/`, 7 file:
Idle/Attack/Attack2/AttackCombo/Dash/Death/Hit, cell 120x80, lihat `animation_config.py`).
Animasi belum perlu dihubungkan di task ini -- itu Fase 3.
**Jangan:** Membuat Mage/Archer, membuat Skill, mengubah `character.py`.
**Selesai kalau:** Bisa `Warrior("Conan")` lalu print `get_effective_stats()` tanpa error.

### Task 1.2 - Skill aktif pertama: `Slash`
**File:** `src/models/skills/slash.py` (baru, buat folder `models/skills/`)
**Lakukan:** Buat class `Slash(Skill)` yang implement `execute(user, target)` -
hitung damage dari `user.get_effective_stats().atk`, panggil `target.base_stats.take_damage()`,
return dict `{"damage": ..., "target": target.name}`.
**Catatan:** Asset punya 2 animasi attack berbeda (`Attack.png`=4 frame, `Attack2.png`=6 frame).
Bisa dipakai nanti sebagai 2 skill berbeda (misal `Slash` pakai animasi Attack,
skill kedua nanti pakai Attack2) -- tapi untuk task ini fokus LOGIC `Slash` saja,
belum perlu dihubungkan ke animasi.
**Jangan:** Membuat skill lain, membuat passive, menyentuh `battle_manager.py`.
**Selesai kalau:** Ada unit test/manual test - 2 Warrior battle 1 skill, HP berkurang sesuai.

### Task 1.3 - Passive skill pertama: `Berserker`
**File:** `src/models/passives/berserker.py` (baru, buat folder `models/passives/`)
**Lakukan:** Buat class `Berserker(PassiveSkill)`, override `on_take_damage()` -
kalau HP karakter di bawah 30% max_hp, beri buff sementara ke ATK (boleh simpan
sebagai atribut sementara di character, misal `character._temp_atk_bonus`).
**Jangan:** Mengubah `Stats.clone_with_bonus()` jadi permanen, membuat passive lain.
**Selesai kalau:** Manual test - Warrior kena damage sampai HP < 30%, ATK naik di battle berikutnya.

### Task 1.4 - Musuh sederhana: `FlyingCreature`
**File:** `src/models/enemies/flying_creature.py` (baru, buat folder `models/enemies/`)
**Lakukan:** Buat class `FlyingCreature(Character)` dengan stats lebih rendah dari Warrior,
beri 1 skill aktif sederhana (mirip pola `Slash`, misal nama `PeckAttack`).
**Catatan asset:** 4 monster SEMUA SUDAH LENGKAP & confirmed, cell 150x150 semua
(satu keluarga asset): `flying_creature/`, `goblin/`, `mushroom/`, `skeleton/`
di `assets/characters/enemies/` (lihat `animation_config.py` untuk masing-masing
`*_ANIMATIONS` dict). Task ini fokus `FlyingCreature` dulu sebagai enemy pertama;
3 lainnya dipakai belakangan untuk variasi encounter (Task 5.1 versi enemy, opsional).
**Jangan:** Membuat sistem encounter/factory, membuat musuh lain.
**Selesai kalau:** `FlyingCreature("Buzzard")` bisa dibuat dan attack balik.

### Task 1.5 - BattleManager versi console
**File:** `src/controllers/battle_manager.py` (isi file placeholder yang sudah ada)
**Lakukan:** Class `BattleManager(party: list[Character], enemies: list[Character])`.
Method `run()` - loop turn berdasarkan `speed` (descending), tiap giliran karakter pakai
skill pertama di `active_skills` ke target hidup pertama dari sisi lawan, print log
ke console, berhenti kalau salah satu sisi semua mati. Panggil hook
`passive_skill.on_take_damage()` setelah damage diterapkan.
**Jangan:** Membuat UI/visual apapun, membuat reward system, membuat map.
**Selesai kalau:** `python -c "..."` jalanin battle 1 Warrior vs 1 Goblin sampai selesai,
log battle muncul jelas di console, salah satu menang.

---

## Fase 2 - Equipment & Reward System (Masih Console)

### Task 2.1 - 2 Equipment konkret
**File:** `src/models/equipment_data.py` (baru)
**Lakukan:** Buat 2 instance `Equipment` konkret (misal "Iron Sword" +5 atk slot WEAPON,
"Leather Armor" +3 defense slot ARMOR).
**Jangan:** Membuat Consumable, membuat sistem drop/loot.
**Selesai kalau:** `warrior.equip(iron_sword)` lalu `get_effective_stats()` naik sesuai bonus.

### Task 2.2 - RewardGenerator
**File:** `src/controllers/reward_generator.py` (baru)
**Lakukan:** Function/class `generate_skill_choices(character, n=3)` - random sample
dari `character.skill_pool` yang belum ada di `active_skills`. Kalau `skill_pool` kosong,
isi dulu 2-3 skill dummy di `Warrior` (Task 1.1) sebagai `skill_pool`.
**Jangan:** Menghubungkan ke BattleManager dulu (itu Task 2.3).
**Selesai kalau:** Manual test - panggil function, dapat list skill yang valid & tidak duplikat.

### Task 2.3 - Integrasi reward ke akhir battle
**File:** `src/controllers/battle_manager.py` (modifikasi `run()`)
**Lakukan:** Setelah party menang, panggil `generate_skill_choices()`, print pilihan
ke console, baca input user (`input()`) untuk pilih, panggil `character.learn_skill()`.
**Jangan:** Membuat node map, membuat visual.
**Selesai kalau:** Battle menang -> muncul 3 pilihan skill di console -> pilih salah satu
-> skill itu ada di `active_skills` karakter.

---

## Fase 3 - Visual Layer (Pygame)

### Task 3.1 - BattleRenderer dasar
**File:** `src/views/battle_renderer.py` (isi file placeholder)
**Lakukan:** Class `BattleRenderer(screen)` dengan method `draw_battle(party, enemies)` -
gambar background dulu (1 image statis dari `assets/backgrounds/`, di-scale/blit penuh
ke screen sebagai layer paling belakang), lalu sprite tiap karakter (pakai `SpriteAnimator`
dari Task sebelumnya, asumsikan tiap `Character` punya atribut `.animator` yang sudah
di-attach), party di kiri, enemies di kanan.
**Catatan asset:** Background SUDAH ADA, 4 pilihan tema di `assets/backgrounds/`:
`graveyard_gate.png`, `graveyard_stones.png`, `castle_hall.png`, `mystic_forest.png`
(semua 1920x1080, rasio 16:9 sama persis dengan screen 1024x576 - tinggal
`pygame.transform.scale()` tanpa distorsi). Untuk task ini cukup pakai SATU
background dulu (hardcode salah satu), pemilihan background sesuai tema
floor/node bisa ditambah belakangan (opsional, bukan bagian Fase 3).
**Jangan:** Membuat HP bar/UI (itu Task 3.2), membuat animasi attack triggered.
**Selesai kalau:** 1 Warrior + 1 Goblin tampil di screen pygame dengan sprite masing-masing,
background statis tampil di belakang mereka.

### Task 3.1b - BattleActor (state machine maju-serang-kembali)
**File:** `src/controllers/battle_actor.py` (baru)
**Lakukan:** Class `BattleActor(character, home_position, anim_set)` dengan state
`IDLE -> MOVING_IN -> ATTACKING -> MOVING_BACK -> IDLE` (gunakan `Enum`).
Method `start_attack(target_position, on_impact)` memicu state `MOVING_IN`.
Method `update(dt)` urus interpolasi posisi (pakai `move_speed`, misal 600px/detik)
dan transisi animasi via `anim_set.switch_animator()` (lihat `AnimationSet` yang
sudah ada di `sprite_animator.py`). Callback `on_impact` dipanggil saat attack
animation selesai, dipakai BattleManager buat trigger damage - JANGAN hitung
damage di file ini, cuma panggil callback-nya.
**Jangan:** Menghubungkan ke BattleRenderer/UI dulu (itu Task 3.3+), bikin animasi
per-frame-hit-timing yang rumit (cukup "selesai animasi = impact" untuk versi awal).
**Selesai kalau:** Manual test - `start_attack()` dipanggil, posisi karakter di
console/print berubah dari home ke target lalu balik, animasi state ikut berubah.

### Task 3.2 - UI sederhana (HP bar + menu)
**File:** `src/views/ui.py` (isi file placeholder)
**Lakukan:** Function `draw_hp_bar(screen, character, x, y)` - dua rect bertumpuk
(background gelap + foreground proporsional HP). Function `draw_menu(screen, options, selected_index, x, y)`
- list text dengan highlight di opsi yang dipilih.
**Jangan:** Menghubungkan ke input keyboard (itu Task 3.3), styling kompleks.
**Selesai kalau:** HP bar berubah panjang kalau HP karakter diturunkan manual untuk test.

### Task 3.3 - Battle loop interaktif (gabungkan logic + visual)
**File:** `src/main.py` (refactor jadi battle scene sungguhan, bukan sprite viewer lagi)
**Lakukan:** Loop pygame yang render `BattleRenderer` + `ui.draw_menu` untuk pilih
Attack/Skill, baca keyboard (atas/bawah/enter), panggil `BattleManager` PER TURN
(bukan `run()` sekali jalan - perlu refactor `BattleManager` jadi step-by-step,
misal method `execute_turn(skill, target)` daripada loop penuh).
**Jangan:** Membuat map/run controller dulu.
**Selesai kalau:** Battle 1v1 bisa dimainkan manual via keyboard, HP bar update tiap aksi.

---

## Fase 4 - Node Map & Roguelike Layer

### Task 4.1 - MapNode & FloorMap
**File:** `src/models/map_node.py` (baru)
**Lakukan:** Class `MapNode` (id, node_type enum BATTLE/TREASURE/REST/BOSS, connections,
is_completed) dan `FloorMap` (layers: list of list MapNode, current_node).
**Jangan:** Membuat generator acak (itu Task 4.2), membuat renderer.

### Task 4.2 - MapGenerator
**File:** `src/controllers/map_generator.py` (baru)
**Lakukan:** Function `generate_floor(floor_number)` - bikin struktur seperti diagram
yang sudah didiskusikan (1 start -> 3 pilihan -> 1 boss), node_type & connections di-set acak
dari pilihan yang tersedia.
**Jangan:** Menghubungkan ke main.py / renderer dulu.

### Task 4.3 - MapRenderer
**File:** `src/views/map_renderer.py` (baru)
**Lakukan:** Gambar node sebagai kotak/lingkaran + garis penghubung (style mirip
diagram referensi sebelumnya), highlight node yang bisa diklik dari posisi sekarang,
deteksi klik mouse untuk pilih node.
**Catatan:** Background map TIDAK perlu gambar/asset apapun - cukup solid color
gelap (misal `screen.fill((20, 20, 30))`), fokus visualnya di node & garis saja.
**Jangan:** Trigger battle/treasure sungguhan (itu Task 4.4).

### Task 4.4 - RunController
**File:** `src/controllers/run_controller.py` (baru)
**Lakukan:** State machine: tampilkan map -> deteksi node dipilih -> kalau BATTLE,
panggil battle scene dari Fase 3 -> menang -> balik ke map dengan node itu `is_completed=True`
-> kalau semua node di layer selesai, generate floor baru (Task 4.2) atau tampilkan boss.
**Jangan:** Permadeath/run summary dulu (itu Fase 5).

---

## Fase 5 - Polish & Karakter Tambahan

### Task 5.1 - ~~Subclass `Mage` dan `Archer`~~ (DI-SKIP)
**Status:** Tidak dikerjakan. Keputusan: project ini fokus 1 karakter pemain (`Warrior`,
pakai `Soldier.png`) saja, karena scope project disengaja dibuat kecil/simple.
Kalau nanti berubah pikiran dan mau nambah karakter, baru aktifkan task ini lagi.

### Task 5.1b - Variasi Enemy (Goblin, Mushroom, Skeleton) ✅ SELESAI
**File:** `src/models/enemies/goblin.py`, `mushroom.py`, `skeleton.py` (baru, masing-masing)
**Lakukan:** Sama seperti Task 1.4 (`FlyingCreature`) tapi untuk 3 monster lain,
masing-masing dengan stats & 1 skill aktif sendiri (boleh beda damage/speed biar
encounter terasa variatif). Asset semua sudah lengkap di `assets/characters/enemies/`.
**Jangan:** Membuat sistem encounter/factory otomatis di task ini (itu di luar
scope planning saat ini, cukup bikin class-nya dulu).
**Catatan implementasi:** `DaggerSlash`, `SporeAttack`, `BoneSlash` sudah ada
sebelumnya tapi belum di-export di `skills/__init__.py` -- sudah diperbaiki.
Stats: Goblin (HP100/ATK20/DEF10/SPD20, lincah-rapuh), Mushroom (HP160/ATK16/DEF14/SPD8,
tanky-lambat), Skeleton (HP140/ATK20/DEF18/SPD12, balanced-shield). Semua masih
ditandai `# TODO: tuning`, belum di-wire ke `run_controller.py` (masih hardcode
FlyingCreature di `_start_combat()`) -- itu task terpisah kalau mau variasi
encounter sungguhan jalan di game.

### Task 5.2 - Permadeath + Run Summary
**File:** `src/controllers/run_controller.py` (modifikasi)
**Lakukan:** Kalau party wipe, tampilkan screen sederhana (floor tercapai, musuh
dikalahkan), kembali ke main menu, reset run state.

### Task 5.3 (Opsional, kalau waktu cukup) - Save Run Stats
**File:** `src/utils/save_manager.py` (baru)
**Lakukan:** Simpan run stats terakhir ke file JSON lokal, tampilkan "best run" di main menu.

---

## Cara Pakai Dokumen Ini dengan AI Agent

Salin **satu task saja** (judul + Lakukan + Jangan + Selesai kalau) ke prompt AI agent,
sertakan juga file-file terkait yang sudah ada (supaya agent tahu konteks/struktur class
yang harus diikuti). Setelah task selesai dan acceptance criteria terpenuhi, baru lanjut
ke task berikutnya secara berurutan (Fase 1 harus selesai semua sebelum mulai Fase 2, dst).
