"""Stereo 2D Audio Engine for Survive The Wild Classic (Pygame + Procedural Fallback)."""

from __future__ import annotations

import math
import os
import random
import sys
from typing import Dict, Optional, Tuple

import numpy as np


def _assets_dir() -> str:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return os.path.join(str(sys._MEIPASS), "assets", "sounds")
    return os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "assets",
        "sounds",
    )


def compute_stereo_pan(
    listener_x: float,
    source_x: float,
    max_dist: float = 22.0,
    base_volume: float = 1.0,
) -> Tuple[float, float]:
    """Compute (left_volume, right_volume) with smooth equal-power stereo panning."""
    dx = source_x - listener_x
    dist = abs(dx)
    atten = max(0.08, 1.0 - (dist / max_dist))
    pan = max(-1.0, min(1.0, dx / 12.0))
    angle = (pan + 1.0) * (math.pi / 4.0)
    left = math.cos(angle) * atten * base_volume
    right = math.sin(angle) * atten * base_volume
    return (max(0.0, min(1.0, left)), max(0.0, min(1.0, right)))


class AudioManager:
    """Loads MIT-licensed original .ogg assets and provides 2D stereo pooling."""

    def __init__(self, enabled: bool = True, music_enabled: bool = True) -> None:
        self.enabled = enabled
        self.music_enabled = music_enabled
        self._pygame = None
        self._sounds: Dict[str, object] = {}
        self._loop_channels: Dict[int, object] = {}
        self._ambience_channel = None
        self._music_channel = None
        self._menu_music_channel = None
        self._initialized = False

        if self.enabled:
            self._init_mixer()

    def _init_mixer(self) -> None:
        try:
            import pygame

            self._pygame = pygame
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            pygame.mixer.set_num_channels(32)
            self._initialized = True
            self._load_sounds()
            self._build_procedural_tones()
        except Exception:
            self._initialized = False

    def _load_sounds(self) -> None:
        if not self._initialized or not self._pygame:
            return
        root = _assets_dir()
        if not os.path.isdir(root):
            return
        for dirpath, _, filenames in os.walk(root):
            for fname in filenames:
                if fname.lower().endswith((".ogg", ".wav")):
                    full = os.path.join(dirpath, fname)
                    rel = os.path.relpath(full, root).replace("\\", "/")
                    key = os.path.splitext(rel)[0]
                    try:
                        self._sounds[key] = self._pygame.mixer.Sound(full)
                    except Exception:
                        pass

    def _make_tone(
        self,
        freq: float,
        duration: float,
        volume: float = 0.25,
        wave: str = "sine",
        freq_end: Optional[float] = None,
    ):
        sr = 44100
        n = int(sr * duration)
        t = np.linspace(0, duration, n, endpoint=False)
        if freq_end is not None:
            f_inst = np.linspace(freq, freq_end, n)
            phase = 2 * np.pi * np.cumsum(f_inst) / sr
        else:
            phase = 2 * np.pi * freq * t

        if wave == "triangle":
            sig = 2.0 * np.abs(2.0 * (phase / (2 * np.pi) % 1.0) - 1.0) - 1.0
        elif wave == "saw":
            sig = 2.0 * (phase / (2 * np.pi) % 1.0) - 1.0
        elif wave == "square":
            sig = np.sign(np.sin(phase))
        else:
            sig = np.sin(phase)

        env = np.ones(n)
        fade = max(1, int(sr * min(0.015, duration * 0.2)))
        env[:fade] = np.linspace(0, 1, fade)
        env[-fade:] = np.linspace(1, 0, fade)
        mono = (sig * env * volume * 32767).astype(np.int16)
        stereo = np.column_stack((mono, mono))
        return self._pygame.sndarray.make_sound(stereo)

    def _build_procedural_tones(self) -> None:
        if not self._initialized or not self._pygame:
            return
        try:
            self._sounds.setdefault(
                "ui_move", self._make_tone(620, 0.045, 0.22, "sine")
            )
            self._sounds.setdefault(
                "ui_select", self._make_tone(880, 0.09, 0.24, "sine", 1120)
            )
            self._sounds.setdefault(
                "ui_boundary", self._make_tone(180, 0.11, 0.28, "triangle", 130)
            )
            self._sounds.setdefault(
                "golden_beacon", self._make_tone(1046, 0.18, 0.16, "sine", 1318)
            )
            self._sounds.setdefault(
                "golden_pickup", self._make_tone(880, 0.28, 0.30, "sine", 1760)
            )
            self._sounds.setdefault(
                "thorn_hum", self._make_tone(145, 0.22, 0.22, "saw", 115)
            )
            self._sounds.setdefault(
                "thorn_hit", self._make_tone(210, 0.22, 0.35, "saw", 75)
            )
            self._sounds.setdefault(
                "wilt", self._make_tone(420, 0.20, 0.20, "triangle", 190)
            )
            self._sounds.setdefault(
                "test_ping", self._make_tone(523.25, 0.35, 0.30, "sine", 659.25)
            )
        except Exception:
            pass

    def play(self, key: str, volume: float = 1.0, pan: float = 0.0) -> None:
        if not self._initialized or key not in self._sounds:
            return
        try:
            snd = self._sounds[key]
            ch = self._pygame.mixer.find_channel(True)
            if ch:
                angle = (max(-1.0, min(1.0, pan)) + 1.0) * (math.pi / 4.0)
                ch.set_volume(math.cos(angle) * volume, math.sin(angle) * volume)
                ch.play(snd)
        except Exception:
            pass

    def play_step(self) -> None:
        idx = random.randint(1, 6)
        key = f"step/{idx}"
        if key in self._sounds:
            self.play(key, volume=0.85)
        else:
            self.play("ui_move", volume=0.5)

    def play_2d(
        self,
        key: str,
        listener_x: float,
        source_x: float,
        base_volume: float = 0.9,
    ) -> None:
        if not self._initialized or key not in self._sounds:
            return
        try:
            left, right = compute_stereo_pan(listener_x, source_x, base_volume=base_volume)
            ch = self._pygame.mixer.find_channel(True)
            if ch:
                ch.set_volume(left, right)
                ch.play(self._sounds[key])
        except Exception:
            pass

    def start_loop_2d(
        self,
        entity_id: int,
        key: str,
        listener_x: float,
        source_x: float,
        base_volume: float = 0.55,
    ) -> None:
        if not self._initialized or key not in self._sounds:
            return
        self.stop_loop(entity_id)
        try:
            ch = self._pygame.mixer.find_channel(False)
            if ch:
                left, right = compute_stereo_pan(
                    listener_x, source_x, base_volume=base_volume
                )
                ch.set_volume(left, right)
                ch.play(self._sounds[key], loops=-1)
                self._loop_channels[entity_id] = ch
        except Exception:
            pass

    def update_loop_2d(
        self,
        entity_id: int,
        listener_x: float,
        source_x: float,
        base_volume: float = 0.55,
    ) -> None:
        ch = self._loop_channels.get(entity_id)
        if not ch:
            return
        try:
            left, right = compute_stereo_pan(
                listener_x, source_x, base_volume=base_volume
            )
            ch.set_volume(left, right)
        except Exception:
            pass

    def stop_loop(self, entity_id: int) -> None:
        ch = self._loop_channels.pop(entity_id, None)
        if ch:
            try:
                ch.stop()
            except Exception:
                pass

    def stop_all_loops(self) -> None:
        for eid in list(self._loop_channels.keys()):
            self.stop_loop(eid)

    def start_menu_music(self) -> None:
        if not self._initialized or not self.music_enabled:
            return
        self.stop_game_ambience()
        if "menu/menumusic" in self._sounds:
            try:
                if not self._menu_music_channel or not self._menu_music_channel.get_busy():
                    ch = self._pygame.mixer.find_channel(True)
                    if ch:
                        ch.set_volume(0.32, 0.32)
                        ch.play(self._sounds["menu/menumusic"], loops=-1)
                        self._menu_music_channel = ch
            except Exception:
                pass

    def stop_menu_music(self) -> None:
        if self._menu_music_channel:
            try:
                self._menu_music_channel.stop()
            except Exception:
                pass
            self._menu_music_channel = None

    def start_game_ambience(self) -> None:
        if not self._initialized:
            return
        self.stop_menu_music()
        if "ambience" in self._sounds:
            try:
                ch = self._pygame.mixer.find_channel(True)
                if ch:
                    ch.set_volume(0.35, 0.35)
                    ch.play(self._sounds["ambience"], loops=-1)
                    self._ambience_channel = ch
            except Exception:
                pass
        if self.music_enabled and "music" in self._sounds:
            try:
                ch = self._pygame.mixer.find_channel(True)
                if ch:
                    ch.set_volume(0.20, 0.20)
                    ch.play(self._sounds["music"], loops=-1)
                    self._music_channel = ch
            except Exception:
                pass

    def stop_game_ambience(self) -> None:
        for attr in ("_ambience_channel", "_music_channel"):
            ch = getattr(self, attr, None)
            if ch:
                try:
                    ch.stop()
                except Exception:
                    pass
                setattr(self, attr, None)

    def set_music_enabled(self, enabled: bool) -> None:
        self.music_enabled = enabled
        if not enabled:
            self.stop_menu_music()
            if self._music_channel:
                try:
                    self._music_channel.stop()
                except Exception:
                    pass
                self._music_channel = None

    def shutdown(self) -> None:
        self.stop_all_loops()
        self.stop_menu_music()
        self.stop_game_ambience()
        if self._initialized and self._pygame:
            try:
                self._pygame.mixer.quit()
            except Exception:
                pass
            self._initialized = False
