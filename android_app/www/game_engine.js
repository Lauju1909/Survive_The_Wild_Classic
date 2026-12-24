/* Deterministic JS Game Engine for Survive The Wild Classic (100% parity with Desktop) */
(function (root) {
  const BOARD_SIZE = 50;
  const CLASSIC_DURATION_SEC = 300;
  const CLASSIC_WIN_SCORE = 150;

  const DIFFICULTIES = {
    easy: { healthDrain: 1.25, spawnSec: 0.9, wiltSec: 18.0, thornChance: 0.1, goldenChance: 0.16, thornDmg: 8 },
    normal: { healthDrain: 1.0, spawnSec: 1.0, wiltSec: 13.0, thornChance: 0.16, goldenChance: 0.12, thornDmg: 12 },
    hard: { healthDrain: 0.78, spawnSec: 1.1, wiltSec: 9.5, thornChance: 0.24, goldenChance: 0.1, thornDmg: 16 },
  };

  class SurviveEngine {
    constructor(mode = "classic", difficulty = "normal", rng = Math.random) {
      this.mode = mode === "wilderness" ? "wilderness" : "classic";
      this.difficulty = DIFFICULTIES[difficulty] ? difficulty : "normal";
      this.rng = rng;
      this.boardSize = BOARD_SIZE;
      this.durationSec = CLASSIC_DURATION_SEC;
      this.reset();
    }

    reset() {
      this.playerX = Math.floor((this.boardSize - 1) / 2);
      this.health = 100;
      this.maxHealth = 100;
      this.score = 0;
      this.elapsed = 0;
      this.running = true;
      this.paused = false;
      this.won = false;
      this.jumpTimer = 0;
      this.jumpDuration = 0.42;
      this.combo = 0;
      this.lastPickup = -10;
      this._healthAcc = 0;
      this._spawnAcc = 0;
      this._nextId = 1;
      this.entities = new Map();
      this._warnings = new Set();
    }

    get isJumping() {
      return this.jumpTimer > 0;
    }

    get remainingTime() {
      return Math.max(0, this.durationSec - this.elapsed);
    }

    _profile() {
      if (this.mode === "classic") {
        return { healthDrain: 1.0, spawnSec: 1.0, wiltSec: null, thornChance: 0, goldenChance: 0, thornDmg: 0 };
      }
      return DIFFICULTIES[this.difficulty];
    }

    togglePause() {
      if (!this.running) return false;
      this.paused = !this.paused;
      return this.paused;
    }

    startJump() {
      if (!this.running || this.paused || this.isJumping) return [];
      this.jumpTimer = this.jumpDuration;
      return [{ kind: "jump", x: this.playerX }];
    }

    move(delta) {
      if (!this.running || this.paused || delta === 0) return [];
      const step = delta < 0 ? -1 : 1;
      const next = this.playerX + step;
      if (next < 0) return [{ kind: "wall", side: "left", x: 0 }];
      if (next >= this.boardSize) return [{ kind: "wall", side: "right", x: this.boardSize - 1 }];
      this.playerX = next;
      const evs = [];
      if (!this.isJumping) evs.push({ kind: "step", x: this.playerX });
      evs.push(...this._checkTile());
      return evs;
    }

    _checkTile() {
      const evs = [];
      const ent = this.entities.get(this.playerX);
      if (!ent) return evs;

      if (ent.kind === "thorn") {
        if (this.isJumping) {
          evs.push({ kind: "thorn_jumped", x: this.playerX });
          return evs;
        }
        this.entities.delete(this.playerX);
        const dmg = this._profile().thornDmg;
        this.health = Math.max(0, this.health - dmg);
        this.combo = 0;
        evs.push({ kind: "thorn_hit", id: ent.id, x: ent.x, damage: dmg, health: this.health });
        if (this.health <= 0) evs.push(...this._finish(false));
        return evs;
      }

      this.entities.delete(this.playerX);
      if (ent.kind === "golden") {
        this.score += 3;
        this.health = Math.min(this.maxHealth, this.health + 10);
        this.combo = this.elapsed - this.lastPickup <= 3.5 ? this.combo + 1 : 1;
        this.lastPickup = this.elapsed;
        evs.push({ kind: "golden_pickup", id: ent.id, x: ent.x, pts: 3, hp: 10, score: this.score, health: this.health });
      } else {
        let bonus = 0;
        if (this.mode === "wilderness") {
          if (this.elapsed - this.lastPickup <= 3.0) {
            this.combo += 1;
            if (this.combo >= 3 && this.combo % 3 === 0) bonus = 1;
          } else {
            this.combo = 1;
          }
          this.lastPickup = this.elapsed;
        }
        this.score += 1 + bonus;
        evs.push({ kind: "pickup", id: ent.id, x: ent.x, score: this.score, combo: this.combo, bonus });
      }
      return evs;
    }

    eat() {
      if (!this.running || this.paused) return [];
      if (this.score <= 0) return [{ kind: "eat_failed", reason: "no_plants" }];
      if (this.health >= this.maxHealth) return [{ kind: "eat_failed", reason: "full_health" }];
      this.score -= 1;
      this.health = Math.min(this.maxHealth, this.health + 5);
      return [{ kind: "eat", health: this.health, score: this.score }];
    }

    nearestPlantHint() {
      let bestDx = null;
      let bestDist = null;
      for (const ent of this.entities.values()) {
        if (ent.kind === "plant" || ent.kind === "golden") {
          const dx = ent.x - this.playerX;
          const d = Math.abs(dx);
          if (bestDist === null || d < bestDist) {
            bestDist = d;
            bestDx = dx;
          }
        }
      }
      return { dx: bestDx, dist: bestDist };
    }

    spawnEntity(forcedX = null, forcedKind = null) {
      if (this.entities.size >= 14) return null;
      let loc = forcedX;
      if (loc === null) {
        const free = [];
        for (let i = 0; i < this.boardSize; i++) {
          if (!this.entities.has(i) && i !== this.playerX) free.push(i);
        }
        if (free.length === 0) return null;
        loc = free[Math.floor(this.rng() * free.length)];
      } else if (loc < 0 || loc >= this.boardSize || this.entities.has(loc)) {
        return null;
      }

      const prof = this._profile();
      let kind = forcedKind;
      if (!kind) {
        const r = this.rng();
        if (r < prof.thornChance) kind = "thorn";
        else if (r < prof.thornChance + prof.goldenChance) kind = "golden";
        else kind = "plant";
      }
      const ent = {
        id: this._nextId++,
        kind,
        x: loc,
        age: 0,
        maxAge: kind === "thorn" ? 16.0 : prof.wiltSec,
      };
      this.entities.set(loc, ent);
      return { kind: "spawn", id: ent.id, entityKind: ent.kind, x: ent.x };
    }

    update(dt) {
      if (!this.running || this.paused || dt <= 0) return [];
      const evs = [];
      this.elapsed += dt;

      if (this.jumpTimer > 0) {
        this.jumpTimer = Math.max(0, this.jumpTimer - dt);
        if (this.jumpTimer === 0) {
          evs.push({ kind: "land", x: this.playerX });
          evs.push(...this._checkTile());
          if (!this.running) return evs;
        }
      }

      const rem = this.remainingTime;
      for (const mark of [120, 60, 30, 10]) {
        if (rem <= mark && !this._warnings.has(mark)) {
          this._warnings.add(mark);
          evs.push({ kind: "time_warning", seconds: mark });
        }
      }

      const prof = this._profile();
      this._healthAcc += dt;
      while (this._healthAcc >= prof.healthDrain && this.running) {
        this._healthAcc -= prof.healthDrain;
        this.health = Math.max(0, this.health - 1);
        if (this.health <= 0) {
          evs.push(...this._finish(false));
          return evs;
        }
      }

      if (this.mode === "wilderness") {
        for (const ent of Array.from(this.entities.values())) {
          ent.age += dt;
          if (ent.maxAge !== null && ent.age >= ent.maxAge) {
            this.entities.delete(ent.x);
            if (ent.kind === "plant" || ent.kind === "golden") {
              this.health = Math.max(0, this.health - 1);
              evs.push({ kind: "plant_wilted", id: ent.id, x: ent.x, health: this.health });
              if (this.health <= 0) {
                evs.push(...this._finish(false));
                return evs;
              }
            } else {
              evs.push({ kind: "thorn_despawn", id: ent.id, x: ent.x });
            }
          }
        }
      }

      this._spawnAcc += dt;
      while (this._spawnAcc >= prof.spawnSec) {
        this._spawnAcc -= prof.spawnSec;
        const s = this.spawnEntity();
        if (s) evs.push(s);
      }

      if (this.elapsed >= this.durationSec) {
        const won = this.health > 0 && (this.score >= CLASSIC_WIN_SCORE || this.mode === "wilderness");
        evs.push(...this._finish(won));
      }
      return evs;
    }

    _finish(won) {
      this.running = false;
      this.won = won;
      return [{ kind: "game_over", won, score: this.score, health: this.health }];
    }
  }

  const api = { BOARD_SIZE, CLASSIC_DURATION_SEC, CLASSIC_WIN_SCORE, SurviveEngine };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.STW_ENGINE = api;
})(typeof window !== "undefined" ? window : globalThis);
