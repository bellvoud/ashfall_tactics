"""
reward_generator.py
Generator reward setelah pertempuran selesai.
Mendukung pemilihan skill dari pool karakter yang belum dikuasai.
"""

import random


def generate_skill_choices(character, n: int = 3) -> list:
    """
    Memilih secara acak n skill dari skill_pool karakter yang belum
    dimiliki di active_skills.
    """
    # Ambil skill yang ada di skill_pool tapi belum ada di active_skills
    # Bandingkan nama skill untuk menghindari duplikasi secara logic
    active_skill_names = {skill.name for skill in character.active_skills}
    available_choices = [
        skill for skill in character.skill_pool
        if skill.name not in active_skill_names
    ]

    # Ambil random sample
    sample_size = min(len(available_choices), n)
    return random.sample(available_choices, sample_size)
