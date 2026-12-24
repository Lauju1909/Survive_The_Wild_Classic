"""Survive The Wild Classic - Accessible Desktop Application (Windows & Linux).

Bilingual (German & English) modernization of Sam Tupy's MIT-licensed
Survive The Wild audio game. Strictly desktop-focused (NVDA/JAWS/Orca via
prism.dll / Tolk.dll / speech-dispatcher; no TalkBack hacks).
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from typing import List, Tuple

import pygame

from core import __version__
from core.audio import AudioManager
from core.game_engine import BOARD_SIZE, GameEvent, SaveManager, SurviveGameEngine
from core.i18n import t
from core.lang_detect import resolve_language
from core.tts import DesktopTTS
from core.updater import check_for_updates, download_and_apply_update


WINDOW_W = 920
WINDOW_H = 440
DIFFICULTIES = ("easy", "normal", "hard")


class SurviveTheWildApp:
    def __init__(self, headless: bool = False) -> None:
        self.headless = headless
        self.saves = SaveManager()
        self.lang_pref = str(self.saves.data.get("language", "auto"))
        self.lang = resolve_language(self.lang_pref)
        self.difficulty = str(self.saves.data.get("difficulty", "normal"))
        self.music_enabled = bool(self.saves.data.get("music", True))

        self.tts = DesktopTTS(lang=self.lang, silent=headless)
        self.audio = AudioManager(enabled=not headless, music_enabled=self.music_enabled)

        self.state = "menu"  # menu, playing, gameover, tutorial, highscores, speaker_test
        self.menu_idx = 0
        self.engine: SurviveGameEngine | None = None
        self.last_status_text = ""
        self.running = True

        # Movement repeat timer (classic: 150ms walk, sprint with Space on press/fast hold)
        self._walk_cooldown = 0.0
        self._speaker_phase = 0
        self._speaker_timer = 0.0
        self._last_result_new_best = False
        self._pending_update: dict | None = None

        self.screen = None
        self.font_lg = None
        self.font_md = None
        self.font_sm = None

        if not self.headless:
            pygame.init()
            pygame.display.set_caption(t("app_title", self.lang))
            self.screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
            self.font_lg = pygame.font.SysFont("segoeui,arial,dejavusans", 28, bold=True)
            self.font_md = pygame.font.SysFont("segoeui,arial,dejavusans", 20)
            self.font_sm = pygame.font.SysFont("segoeui,arial,dejavusans", 15)

    def _say(self, text: str, interrupt: bool = True) -> None:
        self.last_status_text = text
        self.tts.speak(text, interrupt=interrupt)

    def _menu_items(self) -> List[Tuple[str, str]]:
        diff_label = t(f"diff_{self.difficulty}", self.lang)
        music_label = t("on" if self.music_enabled else "off", self.lang)
        return [
            ("play_classic", t("menu_play_classic", self.lang)),
            ("play_wilderness", t("menu_play_wilderness", self.lang)),
            ("difficulty", t("menu_difficulty", self.lang, difficulty=diff_label)),
            ("speaker_test", t("menu_speaker_test", self.lang)),
            ("tutorial", t("menu_tutorial", self.lang)),
            ("highscores", t("menu_highscores", self.lang)),
            ("music", t("menu_music", self.lang, state=music_label)),
            ("language", t("menu_language", self.lang)),
            ("update", t("menu_update", self.lang, version=__version__)),
            ("exit", t("menu_exit", self.lang)),
        ]

    def _toggle_language(self) -> None:
        self.lang = "en" if self.lang == "de" else "de"
        self.lang_pref = self.lang
        self.saves.data["language"] = self.lang_pref
        self.saves.save()
        self.tts.set_language(self.lang)
        if not self.headless:
            pygame.display.set_caption(t("app_title", self.lang))
        self._say(t("lang_switched", self.lang))

    def _enter_menu(self, announce_title: bool = True) -> None:
        self.state = "menu"
        self.audio.stop_all_loops()
        self.audio.stop_game_ambience()
        self.audio.start_menu_music()
        items = self._menu_items()
        self.menu_idx = max(0, min(self.menu_idx, len(items) - 1))
        if announce_title:
            self._say(f"{t('main_menu_title', self.lang)} {items[self.menu_idx][1]}")
        else:
            self._say(items[self.menu_idx][1])

    def _start_game(self, mode: str) -> None:
        self.engine = SurviveGameEngine(mode=mode, difficulty=self.difficulty)
        self.state = "playing"
        self._walk_cooldown = 0.0
        self.audio.stop_menu_music()
        self.audio.play("now", volume=0.9)
        self.audio.start_game_ambience()
        msg_key = "game_start_classic" if mode == "classic" else "game_start_wilderness"
        self._say(t(msg_key, self.lang))
        # Spawn 2 initial plants left & right so player hears immediate action
        ev1 = self.engine.spawn_entity(forced_x=max(2, self.engine.player_x - 8), forced_kind="plant")
        ev2 = self.engine.spawn_entity(forced_x=min(BOARD_SIZE - 3, self.engine.player_x + 9), forced_kind="plant")
        for ev in (ev1, ev2):
            if ev:
                self._handle_game_events([ev])

    def _handle_game_events(self, events: List[GameEvent]) -> None:
        if not self.engine:
            return
        px = self.engine.player_x
        for ev in events:
            k = ev.kind
            d = ev.data
            if k == "step":
                self.audio.play_step()
            elif k == "wall":
                self.audio.play("wall", volume=0.9)
                self._say(t("wall_left" if d["side"] == "left" else "wall_right", self.lang))
            elif k == "jump":
                self.audio.play("jump", volume=0.9)
            elif k == "land":
                self.audio.play("land", volume=0.85)
            elif k == "spawn":
                eid = int(d["entity_id"])
                kind = str(d["kind"])
                ex = int(d["x"])
                snd = "plant" if kind == "plant" else ("golden_beacon" if kind == "golden" else "thorn_hum")
                vol = 0.55 if kind == "plant" else 0.45
                self.audio.start_loop_2d(eid, snd, px, ex, base_volume=vol)
            elif k == "pickup":
                eid = int(d["entity_id"])
                ex = int(d["x"])
                self.audio.stop_loop(eid)
                self.audio.play_2d("pickup", px, ex, base_volume=0.95)
                if int(d.get("bonus", 0)) > 0:
                    self._say(t("combo_bonus", self.lang, combo=d["combo"]))
            elif k == "golden_pickup":
                eid = int(d["entity_id"])
                ex = int(d["x"])
                self.audio.stop_loop(eid)
                self.audio.play_2d("golden_pickup", px, ex, base_volume=1.0)
                self._say(t("golden_pickup", self.lang, pts=d["pts"], hp=d["hp"]))
            elif k == "thorn_hit":
                eid = int(d["entity_id"])
                ex = int(d["x"])
                self.audio.stop_loop(eid)
                self.audio.play_2d("thorn_hit", px, ex, base_volume=1.0)
                self._say(t("thorn_hit", self.lang, dmg=d["damage"]))
            elif k == "thorn_jumped":
                self._say(t("thorn_jumped", self.lang))
            elif k == "plant_wilted":
                eid = int(d["entity_id"])
                ex = int(d["x"])
                self.audio.stop_loop(eid)
                self.audio.play_2d("wilt", px, ex, base_volume=0.75)
            elif k == "thorn_despawn":
                self.audio.stop_loop(int(d["entity_id"]))
            elif k == "eat":
                self.audio.play("eat", volume=0.95)
                self._say(t("eat_done", self.lang, health=d["health"]))
            elif k == "eat_failed":
                key = "eat_no_plants" if d["reason"] == "no_plants" else "eat_full_health"
                self.audio.play("ui_boundary", volume=0.75)
                self._say(t(key, self.lang))
            elif k == "time_warning":
                sec = int(d["seconds"])
                snd_map = {120: "2min", 60: "1min", 30: "30sec", 10: "10sec"}
                key_map = {120: "warn_2min", 60: "warn_1min", 30: "warn_30sec", 10: "warn_10sec"}
                if sec in snd_map:
                    self.audio.play(snd_map[sec], volume=0.95)
                if sec in key_map:
                    self._say(t(key_map[sec], self.lang))
            elif k == "game_over":
                self.audio.stop_all_loops()
                self.audio.stop_game_ambience()
                won = bool(d["won"])
                score = int(d["score"])
                self.audio.play("win" if won else "game_over", volume=0.95)
                self._last_result_new_best = self.saves.record_score(
                    score=score,
                    mode=self.engine.mode,
                    difficulty=self.engine.difficulty,
                    won=won,
                )
                msg = t("win_message" if won else "gameover_message", self.lang, score=score)
                if self._last_result_new_best and score > 0:
                    msg = f"{t('new_highscore', self.lang)} {msg}"
                self.state = "gameover"
                self._say(msg)

        # Update stereo panning of all active loops after movement
        if self.engine and self.state == "playing":
            for ent in self.engine.entities.values():
                vol = 0.55 if ent.kind == "plant" else 0.45
                self.audio.update_loop_2d(ent.entity_id, self.engine.player_x, ent.x, base_volume=vol)

    def _speak_time(self) -> None:
        if not self.engine:
            return
        rem = int(round(self.engine.remaining_time))
        mins, secs = divmod(rem, 60)
        if mins > 0:
            self._say(t("status_time", self.lang, minutes=mins, seconds=secs))
        else:
            self._say(t("status_time_sec", self.lang, seconds=secs))

    def _speak_hint(self) -> None:
        if not self.engine:
            return
        dx, dist = self.engine.nearest_plant_hint()
        if dx is None or dist is None:
            self._say(t("hint_none", self.lang))
        elif dx == 0:
            self._say(t("hint_here", self.lang))
        elif dx < 0:
            self._say(t("hint_left", self.lang, dist=dist))
        else:
            self._say(t("hint_right", self.lang, dist=dist))

    def _handle_key_down(self, key: int, mods: int) -> None:
        if key == pygame.K_l:
            self._toggle_language()
            return

        if self.state == "menu":
            items = self._menu_items()
            if key == pygame.K_UP:
                if self.menu_idx > 0:
                    self.menu_idx -= 1
                    self.audio.play("ui_move", volume=0.7)
                    self._say(items[self.menu_idx][1])
                else:
                    self.audio.play("ui_boundary", volume=0.85)
                    self._say(items[self.menu_idx][1])
            elif key == pygame.K_DOWN:
                if self.menu_idx < len(items) - 1:
                    self.menu_idx += 1
                    self.audio.play("ui_move", volume=0.7)
                    self._say(items[self.menu_idx][1])
                else:
                    self.audio.play("ui_boundary", volume=0.85)
                    self._say(items[self.menu_idx][1])
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self.audio.play("ui_select", volume=0.8)
                action = items[self.menu_idx][0]
                if action == "play_classic":
                    self._start_game("classic")
                elif action == "play_wilderness":
                    self._start_game("wilderness")
                elif action == "difficulty":
                    idx = (DIFFICULTIES.index(self.difficulty) + 1) % len(DIFFICULTIES)
                    self.difficulty = DIFFICULTIES[idx]
                    self.saves.data["difficulty"] = self.difficulty
                    self.saves.save()
                    self._say(self._menu_items()[self.menu_idx][1])
                elif action == "speaker_test":
                    self.state = "speaker_test"
                    self._speaker_phase = 0
                    self._speaker_timer = 0.0
                    self.audio.stop_menu_music()
                    self._say(t("speaker_test_start", self.lang))
                elif action == "tutorial":
                    self.state = "tutorial"
                    self._say(t("tutorial_text", self.lang))
                elif action == "highscores":
                    self.state = "highscores"
                    self._announce_highscores()
                elif action == "music":
                    self.music_enabled = not self.music_enabled
                    self.saves.data["music"] = self.music_enabled
                    self.saves.save()
                    self.audio.set_music_enabled(self.music_enabled)
                    if self.music_enabled:
                        self.audio.start_menu_music()
                    self._say(
                        t(
                            "music_toggled",
                            self.lang,
                            state=t("on" if self.music_enabled else "off", self.lang),
                        )
                    )
                elif action == "language":
                    self._toggle_language()
                elif action == "update":
                    self._run_update_check()
                elif action == "exit":
                    self._say(t("goodbye", self.lang))
                    self.running = False
            elif key == pygame.K_ESCAPE:
                self._say(t("goodbye", self.lang))
                self.running = False

        elif self.state == "update_confirm":
            if key in (pygame.K_RETURN, pygame.K_SPACE) and self._pending_update:
                ver = str(self._pending_update.get("version", ""))
                self._say(t("upd_downloading", self.lang, version=ver))
                ok, info = download_and_apply_update(
                    str(self._pending_update["download_url"]),
                    self._pending_update.get("sha256"),
                )
                self._pending_update = None
                self.state = "tutorial"
                self._say(t("upd_done", self.lang, path=info) if ok else t("upd_error", self.lang, err=info))
            elif key == pygame.K_ESCAPE:
                self._pending_update = None
                self._enter_menu(announce_title=True)

        elif self.state in ("tutorial", "highscores", "gameover"):
            if key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                self._enter_menu(announce_title=True)

        elif self.state == "speaker_test":
            if key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                self._say(t("speaker_test_done", self.lang))
                self._enter_menu(announce_title=False)

        elif self.state == "playing" and self.engine:
            if key == pygame.K_p:
                paused = self.engine.toggle_pause()
                self._say(t("status_paused" if paused else "status_resumed", self.lang))
            elif key == pygame.K_ESCAPE:
                evs = self.engine.abort()
                self._handle_game_events(evs)
            elif key == pygame.K_m:
                self.music_enabled = not self.music_enabled
                self.saves.data["music"] = self.music_enabled
                self.saves.save()
                self.audio.set_music_enabled(self.music_enabled)
                if self.music_enabled:
                    self.audio.start_game_ambience()
                self._say(
                    t(
                        "music_toggled",
                        self.lang,
                        state=t("on" if self.music_enabled else "off", self.lang),
                    )
                )
            elif self.engine.paused:
                return
            elif key == pygame.K_s:
                self._say(t("status_score", self.lang, score=self.engine.score))
            elif key == pygame.K_h:
                self._say(t("status_health", self.lang, health=self.engine.health))
            elif key == pygame.K_t:
                self._speak_time()
            elif key == pygame.K_d:
                self._speak_hint()
            elif key == pygame.K_UP:
                self._handle_game_events(self.engine.start_jump())
            elif key in (pygame.K_LCTRL, pygame.K_RCTRL, pygame.K_e):
                self._handle_game_events(self.engine.eat())
            elif key == pygame.K_LEFT:
                self._handle_game_events(self.engine.move(-1))
                self._walk_cooldown = 0.14
            elif key == pygame.K_RIGHT:
                self._handle_game_events(self.engine.move(1))
                self._walk_cooldown = 0.14

    def _run_update_check(self) -> None:
        self._say(t("upd_checking", self.lang))
        res = check_for_updates(__version__)
        if res.get("error"):
            self.state = "tutorial"
            self._say(t("upd_error", self.lang, err=res["error"]))
        elif res.get("update_available"):
            self._pending_update = res
            self.state = "update_confirm"
            self._say(t("upd_available", self.lang, version=res["version"]))
        else:
            self.state = "tutorial"
            self._say(t("upd_uptodate", self.lang, version=__version__))

    def _announce_highscores(self) -> None:
        scores = list(self.saves.data.get("highscores", []))
        if not scores:
            self._say(t("highscores_empty", self.lang))
            return
        parts = []
        for i, entry in enumerate(scores[:5], start=1):
            mode_str = t("mode_classic" if entry.get("mode") == "classic" else "mode_wilderness", self.lang)
            diff_str = t(f"diff_{entry.get('difficulty', 'normal')}", self.lang)
            res_str = t("result_win" if entry.get("won") else "result_gameover", self.lang)
            parts.append(
                t(
                    "highscore_entry",
                    self.lang,
                    rank=i,
                    score=entry.get("score", 0),
                    mode=mode_str,
                    difficulty=diff_str,
                    result=res_str,
                )
            )
        self._say(t("highscores_header", self.lang, entries=" ".join(parts)))

    def _update(self, dt: float) -> None:
        if self.state == "speaker_test":
            self._speaker_timer -= dt
            if self._speaker_timer <= 0:
                if self._speaker_phase == 0:
                    self._say(t("speaker_left", self.lang))
                    self.audio.play("test_ping", volume=0.95, pan=-1.0)
                    self._speaker_phase = 1
                    self._speaker_timer = 1.6
                elif self._speaker_phase == 1:
                    self._say(t("speaker_center", self.lang))
                    self.audio.play("test_ping", volume=0.95, pan=0.0)
                    self._speaker_phase = 2
                    self._speaker_timer = 1.6
                elif self._speaker_phase == 2:
                    self._say(t("speaker_right", self.lang))
                    self.audio.play("test_ping", volume=0.95, pan=1.0)
                    self._speaker_phase = 3
                    self._speaker_timer = 1.6
                else:
                    self._say(t("speaker_test_done", self.lang))
                    self._enter_menu(announce_title=False)
            return

        if self.state == "playing" and self.engine:
            # Continuous held arrow movement (fast when Space held)
            if not self.engine.paused and not self.headless:
                keys = pygame.key.get_pressed()
                sprint = bool(keys[pygame.K_SPACE])
                interval = 0.065 if sprint else 0.15
                self._walk_cooldown -= dt
                if self._walk_cooldown <= 0:
                    if keys[pygame.K_LEFT]:
                        self._handle_game_events(self.engine.move(-1))
                        self._walk_cooldown = interval
                    elif keys[pygame.K_RIGHT]:
                        self._handle_game_events(self.engine.move(1))
                        self._walk_cooldown = interval

            evs = self.engine.update(dt)
            if evs:
                self._handle_game_events(evs)

    def _draw(self) -> None:
        if self.headless or not self.screen:
            return
        self.screen.fill((12, 18, 22))

        title_surf = self.font_lg.render(
            f"{t('app_title', self.lang)}  v{__version__}  [{self.lang.upper()}]",
            True,
            (130, 235, 165),
        )
        self.screen.blit(title_surf, (24, 18))

        if self.state == "menu":
            items = self._menu_items()
            y = 78
            for idx, (_, label) in enumerate(items):
                selected = idx == self.menu_idx
                color = (255, 240, 120) if selected else (210, 220, 225)
                prefix = "▶ " if selected else "   "
                if selected:
                    pygame.draw.rect(self.screen, (28, 48, 56), (20, y - 4, WINDOW_W - 40, 32), border_radius=6)
                surf = self.font_md.render(prefix + label, True, color)
                self.screen.blit(surf, (28, y))
                y += 36

        elif self.state == "playing" and self.engine:
            # HUD bar
            rem = int(round(self.engine.remaining_time))
            mins, secs = divmod(rem, 60)
            hud = (
                f"HP: {self.engine.health}%   |   "
                f"Score: {self.engine.score}   |   "
                f"Time: {mins:02d}:{secs:02d}   |   "
                f"Pos: {self.engine.player_x + 1}/{BOARD_SIZE}"
            )
            self.screen.blit(self.font_md.render(hud, True, (240, 245, 250)), (24, 68))

            # Health bar
            bar_w = WINDOW_W - 48
            pygame.draw.rect(self.screen, (45, 50, 55), (24, 102, bar_w, 18), border_radius=6)
            hp_w = int(bar_w * (self.engine.health / 100.0))
            hp_col = (70, 210, 110) if self.engine.health > 35 else (235, 80, 75)
            pygame.draw.rect(self.screen, hp_col, (24, 102, hp_w, 18), border_radius=6)

            # 50-tile forest trail visualization
            trail_x = 24
            trail_y = 225
            tile_w = (WINDOW_W - 48) / BOARD_SIZE
            pygame.draw.rect(self.screen, (30, 55, 38), (trail_x, trail_y, WINDOW_W - 48, 36), border_radius=6)

            for ent in self.engine.entities.values():
                cx = int(trail_x + (ent.x + 0.5) * tile_w)
                if ent.kind == "plant":
                    pygame.draw.circle(self.screen, (90, 230, 120), (cx, trail_y + 18), 7)
                elif ent.kind == "golden":
                    pygame.draw.circle(self.screen, (255, 215, 65), (cx, trail_y + 18), 9)
                elif ent.kind == "thorn":
                    pygame.draw.polygon(
                        self.screen,
                        (235, 85, 85),
                        [(cx, trail_y + 5), (cx - 7, trail_y + 30), (cx + 7, trail_y + 30)],
                    )

            # Player marker (elevated during jump)
            px = int(trail_x + (self.engine.player_x + 0.5) * tile_w)
            py = trail_y - 24 if self.engine.is_jumping else trail_y + 18
            pygame.draw.circle(self.screen, (100, 190, 255), (px, py), 11)
            pygame.draw.circle(self.screen, (255, 255, 255), (px, py), 11, 2)

            ctrl_surf = self.font_sm.render(t("hud_controls", self.lang), True, (160, 180, 190))
            self.screen.blit(ctrl_surf, (24, 340))

        else:
            # Info / Tutorial / Highscores / Game Over / Speaker Test
            words = self.last_status_text.split()
            lines: List[str] = []
            cur = ""
            for w in words:
                if len(cur) + len(w) + 1 > 76:
                    lines.append(cur)
                    cur = w
                else:
                    cur = (cur + " " + w).strip()
            if cur:
                lines.append(cur)
            y = 95
            for line in lines[:10]:
                self.screen.blit(self.font_md.render(line, True, (230, 238, 244)), (24, y))
                y += 28

        # Status bar
        status_surf = self.font_sm.render(self.last_status_text[:105], True, (140, 215, 230))
        self.screen.blit(status_surf, (24, WINDOW_H - 34))
        pygame.display.flip()

    def run(self) -> int:
        if self.headless:
            self._enter_menu(announce_title=True)
            self._start_game("classic")
            self._update(1.5)
            self.shutdown()
            return 0

        clock = pygame.time.Clock()
        self._enter_menu(announce_title=True)

        while self.running:
            dt = min(0.05, clock.tick(60) / 1000.0)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_F4 and (event.mod & pygame.KMOD_ALT):
                        self.running = False
                    else:
                        self._handle_key_down(event.key, event.mod)

            self._update(dt)
            self._draw()

        self.shutdown()
        return 0

    def shutdown(self) -> None:
        self.audio.shutdown()
        self.tts.shutdown()
        if not self.headless:
            pygame.quit()


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Survive The Wild Classic")
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Run a headless startup and simulation smoke test and exit.",
    )
    args = parser.parse_args(argv)
    app = SurviveTheWildApp(headless=args.smoke_test)
    rc = app.run()
    if args.smoke_test:
        print(f"SMOKE_TEST_OK SurviveTheWildClassic v{__version__}")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
