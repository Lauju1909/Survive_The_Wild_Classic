"""Comprehensive unit and integration tests for Survive The Wild Classic (Desktop)."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.audio import compute_stereo_pan
from core.game_engine import BOARD_SIZE, CLASSIC_WIN_SCORE, SaveManager, SurviveGameEngine
from core.i18n import TRANSLATIONS, t
from core.tts import DesktopTTS


def test_i18n_complete_parity():
    de_keys = set(TRANSLATIONS["de"].keys())
    en_keys = set(TRANSLATIONS["en"].keys())
    assert de_keys == en_keys, f"Mismatch DE/EN keys: {de_keys ^ en_keys}"
    for lang in ("de", "en"):
        for k, v in TRANSLATIONS[lang].items():
            assert isinstance(v, str) and len(v.strip()) > 0, f"Empty key {lang}.{k}"
    assert "Klassik" in t("menu_play_classic", "de")
    assert "Classic" in t("menu_play_classic", "en")


def test_stereo_pan_directionality():
    left_l, left_r = compute_stereo_pan(listener_x=25, source_x=15)
    assert left_l > left_r
    right_l, right_r = compute_stereo_pan(listener_x=25, source_x=35)
    assert right_r > right_l
    center_l, center_r = compute_stereo_pan(listener_x=25, source_x=25)
    assert abs(center_l - center_r) < 1e-6


def test_classic_movement_and_walls():
    eng = SurviveGameEngine(mode="classic", seed=42)
    assert eng.player_x == 24
    # Move all the way to left edge
    for _ in range(24):
        evs = eng.move(-1)
        assert any(e.kind == "step" for e in evs)
    assert eng.player_x == 0
    wall_evs = eng.move(-1)
    assert wall_evs[0].kind == "wall" and wall_evs[0].data["side"] == "left"
    assert eng.player_x == 0

    # Move all the way to right edge
    for _ in range(BOARD_SIZE - 1):
        eng.move(1)
    assert eng.player_x == BOARD_SIZE - 1
    wall_r = eng.move(1)
    assert wall_r[0].kind == "wall" and wall_r[0].data["side"] == "right"


def test_pickup_and_eat_mechanics():
    eng = SurviveGameEngine(mode="classic", seed=7)
    # Eating with 0 plants fails
    res = eng.eat()
    assert res[0].kind == "eat_failed" and res[0].data["reason"] == "no_plants"

    # Spawn plant right next to player and pick it up
    ev_spawn = eng.spawn_entity(forced_x=eng.player_x + 1, forced_kind="plant")
    assert ev_spawn is not None
    evs = eng.move(1)
    assert any(e.kind == "pickup" for e in evs)
    assert eng.score == 1

    # Full health cannot eat
    res_full = eng.eat()
    assert res_full[0].kind == "eat_failed" and res_full[0].data["reason"] == "full_health"

    # Drain health for 10 seconds then eat
    eng.update(10.0)
    assert eng.health == 90
    res_eat = eng.eat()
    assert res_eat[0].kind == "eat"
    assert eng.health == 95
    assert eng.score == 0


def test_wilderness_thorn_jump_and_hit():
    eng = SurviveGameEngine(mode="wilderness", difficulty="normal", seed=99)
    # Place thorn at player_x + 1 and jump over it
    eng.spawn_entity(forced_x=eng.player_x + 1, forced_kind="thorn")
    eng.start_jump()
    assert eng.is_jumping
    evs_jump = eng.move(1)
    assert any(e.kind == "thorn_jumped" for e in evs_jump)
    assert eng.health == 100

    # Land on safe tile player_x + 2
    eng.move(1)
    eng.update(0.5)
    assert not eng.is_jumping

    # Walk back into thorn without jumping -> takes damage
    evs_hit = eng.move(-1)
    assert any(e.kind == "thorn_hit" for e in evs_hit)
    assert eng.health < 100


def test_wilderness_golden_herb_and_wilting():
    eng = SurviveGameEngine(mode="wilderness", difficulty="hard", seed=12)
    eng.health = 80
    eng.spawn_entity(forced_x=eng.player_x + 1, forced_kind="golden")
    evs = eng.move(1)
    assert any(e.kind == "golden_pickup" for e in evs)
    assert eng.score == 3
    assert eng.health == 90

    # Spawn plant and let it wilt (hard max_age = 9.5s)
    eng.spawn_entity(forced_x=0, forced_kind="plant")
    all_evs = []
    for _ in range(10):
        all_evs.extend(eng.update(1.0))
    assert any(e.kind == "plant_wilted" for e in all_evs)


def test_countdown_warnings_and_classic_win():
    eng = SurviveGameEngine(mode="classic", seed=5)
    eng.score = CLASSIC_WIN_SCORE
    warnings = []
    # Keep player alive by refilling health while simulating 300s
    for _ in range(300):
        eng.health = 100
        evs = eng.update(1.0)
        for e in evs:
            if e.kind == "time_warning":
                warnings.append(e.data["seconds"])
    assert warnings == [120, 60, 30, 10]
    assert not eng.running
    assert eng.won


def test_save_manager_persistence(tmp_path):
    save_file = str(tmp_path / "save.json")
    sm = SaveManager(path=save_file)
    assert sm.record_score(42, "classic", "normal", False) is True
    assert sm.record_score(160, "classic", "normal", True) is True
    assert sm.record_score(100, "wilderness", "hard", False) is False

    sm2 = SaveManager(path=save_file)
    scores = sm2.data["highscores"]
    assert len(scores) == 3
    assert scores[0]["score"] == 160
    assert scores[1]["score"] == 100
    assert scores[2]["score"] == 42


def test_headless_tts_and_smoke():
    tts = DesktopTTS(lang="de", silent=True)
    tts.speak("Test")
    assert tts.history == ["Test"]
    tts.shutdown()
