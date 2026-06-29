# RPG Battle Simulator (Roguelike) - OOP Capstone

## Struktur Folder

```
rpg_battle_simulator/
├── assets/
│   ├── characters/
│   │   ├── warrior/      <- taruh sprite sheet warrior di sini (idle.png, attack.png, dst)
│   │   ├── mage/
│   │   └── archer/
│   ├── effects/          <- sprite sheet VFX skill (slash, fireball, dll)
│   ├── sfx/               <- sudah ada
│   └── fonts/             <- pixel font kalau mau (opsional)
├── src/
│   ├── models/             <- LOGIC murni, tidak tahu soal pygame/sprite
│   │   ├── stats.py        Stats: HP/ATK/DEF/SPD + cara hitung effective stats
│   │   ├── skill.py        Skill (aktif) & PassiveSkill (abstract, hook event)
│   │   ├── item.py         Item, Equipment, Consumable
│   │   └── character.py    Character: gabungan Stats + Equipment + Skill
│   ├── views/               <- VISUAL, urus gambar & animasi
│   │   ├── sprite_animator.py   sudah ada starter code (slicing sprite sheet)
│   │   ├── battle_renderer.py   TODO
│   │   └── ui.py                TODO (HP bar, menu Attack/Skill/Item)
│   ├── controllers/         <- ATURAN ALUR, menghubungkan model & view
│   │   └── battle_manager.py    TODO (turn order, panggil skill, trigger passive)
│   └── main.py             <- entry point, sudah bisa dijalankan (sanity check)
└── requirements.txt
```

## Setup di Windows

```powershell
# 1. Masuk ke folder project
cd rpg_battle_simulator

# 2. Buat virtual environment
python -m venv venv

# 3. Aktifkan venv
venv\Scripts\activate

# 4. Install dependency
pip install -r requirements.txt

# 5. Jalankan sanity check
python src\main.py
```

Kalau window hitam terbuka tanpa error, berarti pygame + struktur project sudah siap.

## Cara Pasang Asset

1. Taruh sprite sheet warrior di `assets/characters/warrior/idle.png` (atau nama lain,
   tinggal sesuaikan path di `main.py` baris yang manggil `load_image_safe`).
2. Sesuaikan ukuran sprite dengan kelipatan bulat dari native resolution asset
   (contoh: source 32px -> pakai 64/96/128, JANGAN angka pecahan kayak 100).
3. Effect skill ditaruh di `assets/effects/`, akan dipakai nanti di `battle_renderer.py`.
4. SFX yang sudah kamu punya tinggal taruh di `assets/sfx/`.

## Langkah Selanjutnya (urutan disarankan)

1. Jalankan `main.py` dulu, pastikan asset warrior muncul di window (ganti placeholder magenta).
2. Lengkapi `SpriteAnimator` dengan animasi idle yang benar-benar jalan.
3. Bikin subclass `Character` pertama (`Warrior`) di file baru `models/warrior.py`.
4. Bikin 1 `Skill` aktif konkret (misal `Slash`) dan 1 `PassiveSkill` (misal `Berserker`).
5. Baru lanjut ke `battle_manager.py` buat jalankan battle 1v1 sederhana di console dulu,
   sebelum dihubungkan ke visual.
