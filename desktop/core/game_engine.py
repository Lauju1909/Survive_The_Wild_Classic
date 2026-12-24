"""Core deterministic game engine for Survive The Wild Classic.

Decoupled from Pygame rendering/input so every rule, edge case, and
localization key can be verified automatically via pytest.
"""

from __future__ import annotations

import json
import os
import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


BOARD_SIZE = 50
CLASSIC_DURATION_SEC = 300.0  # 5 minutes (original survive.nvgt: 300000 ms)
CLASSIC_WIN_SCORE = 150

DIFFICULTY_PROFILES = {
    "easy": {
        "health_drain_sec": 1.25,
        "plant_spawn_sec": 0.90,
        "wilt_lifetime_sec": 18.0,
        "thorn_chance": 0.10,
        "golden_chance": 0.16,
        "thorn_damage": 8,
    },
    "normal": {
        "health_drain_sec": 1.00,
        "plant_spawn_sec": 1.00,
        "wilt_lifetime_sec": 13.0,
        "thorn_chance": 0.16,
        "golden_chance": 0.12,
        "thorn_damage": 12,
    },
    "hard": {
        "health_drain_sec": 0.78,
        "plant_spawn_sec": 1.10,
        "wilt_lifetime_sec": 9.5,
        "thorn_chance": 0.24,
        "golden_chance": 0.10,
        "thorn_damage": 16,
    },
}


@dataclass
class TrailEntity:
    entity_id: int
    kind: str  # "plant", "golden", "thorn"
    x: int
    age: float = 0.0
    max_age: Optional[float] = None


@dataclass
class GameEvent:
    kind: str
    data: Dict[str, object] = field(default_factory=dict)


class SurviveGameEngine:
    """Stateful engine supporting Classic (faithful) and Wilderness (enhanced) modes."""

    def __init__(
        self,
        mode: str = "classic",
        difficulty: str = "normal",
        seed: Optional[int] = None,
    ) -> None:
        self.mode = mode if mode in ("classic", "wilderness") else "classic"
        self.difficulty = (
            difficulty if difficulty in DIFFICULTY_PROFILES else "normal"
        )
        self.rng = random.Random(seed)
        self.board_size = BOARD_SIZE
        self.duration_sec = CLASSIC_DURATION_SEC
        self.reset()

    def reset(self) -> None:
        self.player_x: int = (self.board_size - 1) // 2  # 24
        self.health: int = 100
        self.max_health: int = 100
        self.score: int = 0
        self.plants_collected: int = 0
        self.plants_eaten: int = 0
        self.elapsed: float = 0.0
        self.running: bool = True
        self.paused: bool = False
        self.won: bool = False
        self.aborted: bool = False

        # Jump state
        self.jump_timer: float = 0.0
        self.jump_duration: float = 0.42

        # Combo state (Wilderness mode)
        self.combo: int = 0
        self.last_pickup_time: float = -10.0

        # Timers
        self._health_acc: float = 0.0
        self._spawn_acc: float = 0.0
        self._next_entity_id: int = 1

        # Board map: x -> TrailEntity
        self.entities: Dict[int, TrailEntity] = {}
        self._warnings_fired: set[int] = set()

    @property
    def is_jumping(self) -> bool:
        return self.jump_timer > 0.0

    @property
    def remaining_time(self) -> float:
        return max(0.0, self.duration_sec - self.elapsed)

    def _profile(self) -> Dict[str, float]:
        if self.mode == "classic":
            return {
                "health_drain_sec": 1.0,
                "plant_spawn_sec": 1.0,
                "wilt_lifetime_sec": None,
                "thorn_chance": 0.0,
                "golden_chance": 0.0,
                "thorn_damage": 0,
            }
        return DIFFICULTY_PROFILES[self.difficulty]

    def toggle_pause(self) -> bool:
        if not self.running:
            return False
        self.paused = not self.paused
        return self.paused

    def abort(self) -> List[GameEvent]:
        if not self.running:
            return []
        self.aborted = True
        self.running = False
        self.won = False
        return [GameEvent("game_over", {"won": False, "score": self.score, "aborted": True})]

    def start_jump(self) -> List[GameEvent]:
        if not self.running or self.paused or self.is_jumping:
            return []
        self.jump_timer = self.jump_duration
        return [GameEvent("jump", {"x": self.player_x})]

    def move(self, delta: int) -> List[GameEvent]:
        if not self.running or self.paused or delta == 0:
            return []
        step = -1 if delta < 0 else 1
        target_x = self.player_x + step
        if target_x < 0:
            return [GameEvent("wall", {"side": "left", "x": 0})]
        if target_x >= self.board_size:
            return [GameEvent("wall", {"side": "right", "x": self.board_size - 1})]

        self.player_x = target_x
        events: List[GameEvent] = []
        if not self.is_jumping:
            events.append(GameEvent("step", {"x": self.player_x}))
        events.extend(self._check_tile_interaction())
        return events

    def _check_tile_interaction(self) -> List[GameEvent]:
        events: List[GameEvent] = []
        ent = self.entities.get(self.player_x)
        if ent is None:
            return events

        if ent.kind == "thorn":
            if self.is_jumping:
                events.append(GameEvent("thorn_jumped", {"x": self.player_x}))
                return events
            # Hit thorn bush!
            del self.entities[self.player_x]
            dmg = int(self._profile()["thorn_damage"])
            self.health = max(0, self.health - dmg)
            self.combo = 0
            events.append(
                GameEvent(
                    "thorn_hit",
                    {"entity_id": ent.entity_id, "x": ent.x, "damage": dmg, "health": self.health},
                )
            )
            if self.health <= 0:
                events.extend(self._finish_game(won=False))
            return events

        # Plants and golden herbs can be picked up even while landing/moving over tile
        del self.entities[self.player_x]
        self.plants_collected += 1

        if ent.kind == "golden":
            pts = 3
            hp = 10
            self.score += pts
            self.health = min(self.max_health, self.health + hp)
            self.combo = self.combo + 1 if (self.elapsed - self.last_pickup_time <= 3.5) else 1
            self.last_pickup_time = self.elapsed
            events.append(
                GameEvent(
                    "golden_pickup",
                    {
                        "entity_id": ent.entity_id,
                        "x": ent.x,
                        "pts": pts,
                        "hp": hp,
                        "score": self.score,
                        "health": self.health,
                    },
                )
            )
        else:
            bonus = 0
            if self.mode == "wilderness":
                if self.elapsed - self.last_pickup_time <= 3.0:
                    self.combo += 1
                    if self.combo >= 3 and self.combo % 3 == 0:
                        bonus = 1
                else:
                    self.combo = 1
                self.last_pickup_time = self.elapsed
            self.score += 1 + bonus
            events.append(
                GameEvent(
                    "pickup",
                    {
                        "entity_id": ent.entity_id,
                        "x": ent.x,
                        "score": self.score,
                        "combo": self.combo,
                        "bonus": bonus,
                    },
                )
            )

        return events

    def eat(self) -> List[GameEvent]:
        if not self.running or self.paused:
            return []
        if self.score <= 0:
            return [GameEvent("eat_failed", {"reason": "no_plants"})]
        if self.health >= self.max_health:
            return [GameEvent("eat_failed", {"reason": "full_health"})]

        self.score -= 1
        self.plants_eaten += 1
        self.health = min(self.max_health, self.health + 5)
        return [
            GameEvent(
                "eat",
                {"health": self.health, "score": self.score},
            )
        ]

    def nearest_plant_hint(self) -> Tuple[Optional[int], Optional[int]]:
        """Return (signed_dx, abs_dist) to closest collectible plant/golden herb."""
        best_dx: Optional[int] = None
        best_dist: Optional[int] = None
        for ent in self.entities.values():
            if ent.kind in ("plant", "golden"):
                dx = ent.x - self.player_x
                dist = abs(dx)
                if best_dist is None or dist < best_dist:
                    best_dist = dist
                    best_dx = dx
        return best_dx, best_dist

    def spawn_entity(self, forced_x: Optional[int] = None, forced_kind: Optional[str] = None) -> Optional[GameEvent]:
        if len(self.entities) >= 14:
            return None

        if forced_x is not None:
            loc = forced_x
            if loc < 0 or loc >= self.board_size or loc in self.entities:
                return None
        else:
            candidates = [
                i for i in range(self.board_size)
                if i not in self.entities and i != self.player_x
            ]
            if not candidates:
                return None
            loc = self.rng.choice(candidates)

        prof = self._profile()
        if forced_kind is not None:
            kind = forced_kind
        else:
            roll = self.rng.random()
            if roll < prof["thorn_chance"]:
                kind = "thorn"
            elif roll < prof["thorn_chance"] + prof["golden_chance"]:
                kind = "golden"
            else:
                kind = "plant"

        max_age = prof["wilt_lifetime_sec"]
        if kind == "thorn":
            max_age = 16.0

        ent = TrailEntity(
            entity_id=self._next_entity_id,
            kind=kind,
            x=loc,
            age=0.0,
            max_age=max_age,
        )
        self._next_entity_id += 1
        self.entities[loc] = ent
        return GameEvent("spawn", {"entity_id": ent.entity_id, "kind": ent.kind, "x": ent.x})

    def update(self, dt: float) -> List[GameEvent]:
        """Advance simulation by dt seconds; returns list of audio/UI events."""
        if not self.running or self.paused or dt <= 0:
            return []

        events: List[GameEvent] = []
        self.elapsed += dt

        # Jump countdown
        if self.jump_timer > 0.0:
            self.jump_timer = max(0.0, self.jump_timer - dt)
            if self.jump_timer == 0.0:
                events.append(GameEvent("land", {"x": self.player_x}))
                events.extend(self._check_tile_interaction())
                if not self.running:
                    return events

        # Time warnings (2min, 1min, 30s, 10s)
        rem = self.remaining_time
        for mark in (120, 60, 30, 10):
            if rem <= mark and mark not in self._warnings_fired:
                self._warnings_fired.add(mark)
                events.append(GameEvent("time_warning", {"seconds": mark}))

        # Health drain
        prof = self._profile()
        drain_interval = prof["health_drain_sec"]
        self._health_acc += dt
        while self._health_acc >= drain_interval and self.running:
            self._health_acc -= drain_interval
            self.health = max(0, self.health - 1)
            if self.health <= 0:
                events.extend(self._finish_game(won=False))
                return events

        # Entity wilting / expiry (Wilderness mode)
        if self.mode == "wilderness":
            expired: List[TrailEntity] = []
            for ent in list(self.entities.values()):
                ent.age += dt
                if ent.max_age is not None and ent.age >= ent.max_age:
                    expired.append(ent)
            for ent in expired:
                self.entities.pop(ent.x, None)
                if ent.kind in ("plant", "golden"):
                    self.health = max(0, self.health - 1)
                    events.append(
                        GameEvent(
                            "plant_wilted",
                            {"entity_id": ent.entity_id, "x": ent.x, "health": self.health},
                        )
                    )
                    if self.health <= 0:
                        events.extend(self._finish_game(won=False))
                        return events
                else:
                    events.append(GameEvent("thorn_despawn", {"entity_id": ent.entity_id, "x": ent.x}))

        # Spawning
        spawn_interval = prof["plant_spawn_sec"]
        self._spawn_acc += dt
        while self._spawn_acc >= spawn_interval:
            self._spawn_acc -= spawn_interval
            ev = self.spawn_entity()
            if ev:
                events.append(ev)

        # Time limit check
        if self.elapsed >= self.duration_sec:
            won = self.health > 0 and (
                self.score >= CLASSIC_WIN_SCORE or self.mode == "wilderness"
            )
            # In Classic mode, surviving 5 full minutes with >= 150 wins (original rule),
            # or surviving 5 min in Wilderness wins.
            events.extend(self._finish_game(won=won))

        return events

    def _finish_game(self, won: bool) -> List[GameEvent]:
        self.running = False
        self.won = won
        return [
            GameEvent(
                "game_over",
                {
                    "won": won,
                    "score": self.score,
                    "health": self.health,
                    "elapsed": self.elapsed,
                    "aborted": False,
                },
            )
        ]


class SaveManager:
    """Persistent JSON settings and top-10 highscores."""

    def __init__(self, path: Optional[str] = None) -> None:
        if path is None:
            base = os.path.join(os.path.expanduser("~"), ".survive_the_wild_classic")
            os.makedirs(base, exist_ok=True)
            path = os.path.join(base, "save.json")
        self.path = path
        self.data = self._load()

    def _default(self) -> Dict[str, object]:
        return {
            "language": "auto",
            "difficulty": "normal",
            "music": True,
            "highscores": [],
        }

    def _load(self) -> Dict[str, object]:
        if not os.path.exists(self.path):
            return self._default()
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            base = self._default()
            base.update(loaded)
            return base
        except Exception:
            return self._default()

    def save(self) -> None:
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def record_score(self, score: int, mode: str, difficulty: str, won: bool) -> bool:
        scores: List[Dict[str, object]] = list(self.data.get("highscores", []))
        prev_best = scores[0]["score"] if scores else -1
        scores.append(
            {
                "score": int(score),
                "mode": mode,
                "difficulty": difficulty,
                "won": bool(won),
            }
        )
        scores.sort(key=lambda item: int(item["score"]), reverse=True)
        self.data["highscores"] = scores[:10]
        self.save()
        return int(score) > int(prev_best)
