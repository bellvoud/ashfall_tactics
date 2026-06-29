"""
save_manager.py
Mengelola penyimpanan dan pembacaan run stats ke/dari file JSON lokal.

File JSON disimpan di: src/save_data.json
Struktur JSON:
{
    "last_run": {
        "floor_reached":    int,
        "enemies_defeated": int
    },
    "best_run": {
        "floor_reached":    int,
        "enemies_defeated": int
    }
}
"""

import json
import os

# Letakkan save_data.json satu level di atas utils/ → yaitu di src/
_SAVE_FILE = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "save_data.json")
)

_DEFAULT_STATS: dict = {
    "floor_reached":    1,
    "enemies_defeated": 0,
}


# ------------------------------------------------------------------ #
#  Helpers internal                                                    #
# ------------------------------------------------------------------ #

def _load_raw() -> dict:
    """Baca file JSON mentah. Return dict kosong jika belum ada / corrupt."""
    if not os.path.exists(_SAVE_FILE):
        return {}
    try:
        with open(_SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
    except (json.JSONDecodeError, OSError):
        pass
    return {}


def _write_raw(data: dict) -> None:
    """Tulis dict ke file JSON dengan pretty-print."""
    try:
        with open(_SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except OSError as exc:
        print(f"[SaveManager] Gagal menulis save file: {exc}")


def _is_better(new: dict, old: dict) -> bool:
    """
    Return True jika run 'new' lebih baik dari 'old'.
    Kriteria: lantai lebih tinggi → menang.
              lantai sama → musuh lebih banyak → menang.
    """
    f_new, k_new = new.get("floor_reached", 1), new.get("enemies_defeated", 0)
    f_old, k_old = old.get("floor_reached", 1), old.get("enemies_defeated", 0)
    return f_new > f_old or (f_new == f_old and k_new > k_old)


# ------------------------------------------------------------------ #
#  Public API                                                          #
# ------------------------------------------------------------------ #

def save_run(run_stats: dict) -> bool:
    """
    Simpan run_stats sebagai last_run dan perbarui best_run jika lebih baik.

    Return True jika run ini merupakan best run baru.
    """
    data = _load_raw()

    current = {
        "floor_reached":    run_stats.get("floor_reached",    1),
        "enemies_defeated": run_stats.get("enemies_defeated",  0),
    }

    data["last_run"] = current

    best     = data.get("best_run", _DEFAULT_STATS.copy())
    is_new_best = _is_better(current, best)
    if is_new_best:
        data["best_run"] = current

    _write_raw(data)
    return is_new_best


def load_best_run() -> dict | None:
    """
    Return dict best_run, atau None jika belum ada data tersimpan sama sekali.
    """
    data = _load_raw()
    best = data.get("best_run")
    if best is None:
        return None
    return {
        "floor_reached":    best.get("floor_reached",    1),
        "enemies_defeated": best.get("enemies_defeated",  0),
    }


def load_last_run() -> dict | None:
    """Return dict last_run, atau None jika belum ada."""
    data = _load_raw()
    last = data.get("last_run")
    if last is None:
        return None
    return {
        "floor_reached":    last.get("floor_reached",    1),
        "enemies_defeated": last.get("enemies_defeated",  0),
    }