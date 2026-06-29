"""
animation_config.py
Konfigurasi sprite untuk Warrior (asset: "Knight", 7 file terpisah per animasi).

Cell size dan jumlah frame di bawah ini SUDAH DIKONFIRMASI dari analisis pixel
langsung (bukan tebakan) -- semua file pakai cell 120x80px.

Catatan: AttackCombo.png frame-nya identik dengan gabungan Attack.png (4 frame)
+ Attack2.png (6 frame) berurutan. Kemungkinan besar ini cuma versi gabungan,
bukan animasi unik baru -- boleh dipakai sebagai skill ultimate/combo opsional,
atau diabaikan kalau attack1 & attack2 dianggap cukup.

Soldier.png (asset sebelumnya) SUDAH DI-DROP, tidak dipakai lagi.
"""

WARRIOR_CELL_SIZE = (120, 80)  # (width, height) dalam px, sama untuk semua animasi

WARRIOR_ANIMATIONS = {
    "idle":         {"file": "Idle.png",        "frame_count": 10},
    "attack1":      {"file": "Attack.png",       "frame_count": 4},
    "attack2":      {"file": "Attack2.png",      "frame_count": 6},
    "attack_combo": {"file": "AttackCombo.png",  "frame_count": 10},  # opsional, lihat catatan di atas
    "dash":         {"file": "Dash.png",         "frame_count": 2},
    "death":        {"file": "Death.png",        "frame_count": 10},
    "hit":          {"file": "Hit.png",          "frame_count": 1},   # cuma 1 frame statis
}

# --- Musuh ---

# Flying Creature: LENGKAP, confirmed dari analisis pixel langsung. Cell 150x150.
FLYING_CREATURE_CELL_SIZE = (150, 150)

FLYING_CREATURE_ANIMATIONS = {
    "flight":    {"file": "Flight.png",    "frame_count": 8},  # dipakai juga sebagai 'idle' bergerak
    "take_hit":  {"file": "Take_Hit.png",  "frame_count": 4},
    "attack":    {"file": "Attack.png",    "frame_count": 8},
    "death":     {"file": "Death.png",     "frame_count": 4},
}

# Goblin: LENGKAP, confirmed dari analisis pixel (cell 150x150, sama seperti
# Flying Creature). Catatan: Attack & Take_Hit awalnya kedetect frame lebih
# banyak dari seharusnya akibat ujung pedang "nyembur" ke kolom sebelah saat
# swing -- sudah dikoreksi pakai total_width/150 (lebih akurat untuk asset ini).
GOBLIN_CELL_SIZE = (150, 150)

GOBLIN_ANIMATIONS = {
    "idle":      {"file": "Idle.png",      "frame_count": 4},
    "run":       {"file": "Run.png",       "frame_count": 8},
    "attack":    {"file": "Attack.png",    "frame_count": 8},
    "death":     {"file": "Death.png",     "frame_count": 4},
    "take_hit":  {"file": "Take_Hit.png",  "frame_count": 4},
}

# Mushroom: LENGKAP, cell 150x150 (satu keluarga asset dengan Flying Creature
# & Goblin). Attack.png punya anomali deteksi sama seperti Goblin (9 vs 8 -
# tetap 8 frame real, lihat catatan di GOBLIN_ANIMATIONS).
MUSHROOM_CELL_SIZE = (150, 150)

MUSHROOM_ANIMATIONS = {
    "idle":      {"file": "Idle.png",      "frame_count": 4},
    "run":       {"file": "Run.png",       "frame_count": 8},
    "attack":    {"file": "Attack.png",    "frame_count": 8},
    "death":     {"file": "Death.png",     "frame_count": 4},
    "take_hit":  {"file": "Take_Hit.png",  "frame_count": 4},
}

# Skeleton: LENGKAP, cell 150x150. Sama seperti Mushroom/Goblin, Attack.png
# tetap 8 frame real (bukan 9).
SKELETON_CELL_SIZE = (150, 150)

SKELETON_ANIMATIONS = {
    "idle":      {"file": "Idle.png",      "frame_count": 4},
    "walk":      {"file": "Walk.png",      "frame_count": 4},
    "attack":    {"file": "Attack.png",    "frame_count": 8},
    "death":     {"file": "Death.png",     "frame_count": 4},
    "shield":    {"file": "Shield.png",    "frame_count": 4},
    "take_hit":  {"file": "Take_Hit.png",  "frame_count": 4},
}
