/* Survive The Wild Classic - Android / TalkBack Controller */
(function () {
  const { t, resolveLang } = window.STW_I18N;
  const { BOARD_SIZE, SurviveEngine } = window.STW_ENGINE;
  const { AriaQueue, AccessibleAudioEngine } = window.STW_AUDIO;

  const STORAGE_KEY = "stw_classic_save_v1";
  const DIFFS = ["easy", "normal", "hard"];

  const aria = new AriaQueue("sr-announcer");
  const audio = new AccessibleAudioEngine();

  let state = loadSave();
  let engine = null;
  let rafId = null;
  let lastTs = 0;

  function loadSave() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = Object.assign({ langPref: "auto", difficulty: "normal", music: true, highscores: [] }, JSON.parse(raw));
        parsed.lang = resolveLang(parsed.langPref === "auto" ? null : parsed.lang);
        return parsed;
      }
    } catch (_) {}
    return { langPref: "auto", lang: resolveLang("auto"), difficulty: "normal", music: true, highscores: [] };
  }

  function persist() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (_) {}
  }

  function say(text, priority = "assertive") {
    const banner = document.getElementById("status-banner");
    if (banner) banner.textContent = text;
    aria.announce(text, priority);
  }

  function applyLang() {
    const lang = state.lang;
    document.documentElement.lang = lang;
    const set = (id, key, params) => {
      const el = document.getElementById(id);
      if (el) el.textContent = t(key, lang, params);
    };
    const setAria = (id, key, params) => {
      const el = document.getElementById(id);
      if (el) el.setAttribute("aria-label", t(key, lang, params));
    };

    set("hdr-title", "appTitle");
    set("hdr-badge", "badgeVersion");
    set("menu-heading", "menuHeading");
    set("btn-play-classic", "btnClassic");
    set("btn-play-wilderness", "btnWilderness");
    set("btn-difficulty", "btnDifficulty", { difficulty: t("diff_" + state.difficulty, lang) });
    set("btn-tutorial", "btnTutorial");
    set("btn-highscores", "btnHighscores");
    set("btn-back", "btnBack");
    set("btn-pause", engine && engine.paused ? "btnResume" : "btnPause");
    set("btn-jump", "btnJump");
    set("btn-left", "btnLeft");
    set("btn-right", "btnRight");
    set("btn-eat", "btnEat");
    set("btn-sprint-left", "btnSprintLeft");
    set("btn-sprint-right", "btnSprintRight");
    set("btn-hint", "btnHint");
    set("btn-status", "btnStatus");

    setAria("btn-lang", "btnLang");
    setAria("btn-stereo", "btnStereo");
    setAria("btn-music", "btnMusic");
    setAria("btn-update", "btnUpdate");
    const langBtn = document.getElementById("btn-lang");
    if (langBtn) langBtn.textContent = lang === "de" ? "🇩🇪" : "🇬🇧";
  }

  function showView(name) {
    const menu = document.getElementById("view-menu");
    const game = document.getElementById("view-game");
    menu.hidden = name !== "menu";
    game.hidden = name !== "game";
  }

  function startGame(mode) {
    audio.preloadDefaults();
    audio.musicEnabled = state.music;
    engine = new SurviveEngine(mode, state.difficulty);
    showView("game");
    applyLang();
    audio.playBuffer("now", 0, 0.9, { f: 520, d: 180, fe: 780 });
    audio.startAmbience();
    say(t(mode === "classic" ? "gameStartClassic" : "gameStartWilderness", state.lang));

    const s1 = engine.spawnEntity(Math.max(2, engine.playerX - 8), "plant");
    const s2 = engine.spawnEntity(Math.min(BOARD_SIZE - 3, engine.playerX + 9), "plant");
    handleEvents([s1, s2].filter(Boolean));
    updateHud();
    drawTrail();

    lastTs = performance.now();
    if (rafId) cancelAnimationFrame(rafId);
    rafId = requestAnimationFrame(loop);
  }

  function stopToMenu() {
    if (rafId) cancelAnimationFrame(rafId);
    rafId = null;
    audio.stopAllLoops();
    audio.stopAmbience();
    engine = null;
    showView("menu");
    audio.triggerFeedback("tap");
    say(t("menuHeading", state.lang));
  }

  function loop(ts) {
    if (!engine) return;
    const dt = Math.min(0.05, Math.max(0, (ts - lastTs) / 1000));
    lastTs = ts;
    const evs = engine.update(dt);
    if (evs.length) handleEvents(evs);
    updateHud();
    drawTrail();
    if (engine && engine.running) {
      rafId = requestAnimationFrame(loop);
    }
  }

  function handleEvents(events) {
    if (!engine) return;
    const px = engine.playerX;
    for (const ev of events) {
      if (ev.kind === "step") {
        const idx = 1 + Math.floor(Math.random() * 6);
        audio.playBuffer(`step/${idx}`, 0, 0.85, { f: 220, d: 45, t: "triangle" });
        audio.vibrate(10);
      } else if (ev.kind === "wall") {
        audio.playBuffer("wall", ev.side === "left" ? -0.9 : 0.9, 0.9, { f: 150, d: 120, t: "triangle", fe: 100 });
        audio.vibrate([25, 35, 25]);
        say(t(ev.side === "left" ? "wallLeft" : "wallRight", state.lang));
      } else if (ev.kind === "jump") {
        audio.playBuffer("jump", 0, 0.9, { f: 320, d: 140, fe: 680 });
      } else if (ev.kind === "land") {
        audio.playBuffer("land", 0, 0.85, { f: 240, d: 90, fe: 140 });
      } else if (ev.kind === "spawn") {
        audio.startLoop2d(ev.id, ev.entityKind, px, ev.x);
      } else if (ev.kind === "pickup") {
        audio.stopLoop(ev.id);
        const pan = Math.max(-1, Math.min(1, (ev.x - px) / 12));
        audio.playBuffer("pickup", pan, 0.95, { f: 780, d: 120, fe: 1180 });
        audio.vibrate([15, 25, 15]);
        if (ev.bonus > 0) say(t("comboBonus", state.lang, { combo: ev.combo }));
      } else if (ev.kind === "golden_pickup") {
        audio.stopLoop(ev.id);
        audio.playTone(880, 260, "sine", 0, 0.32, 1760);
        audio.vibrate([20, 30, 40]);
        say(t("goldenPickup", state.lang, { pts: ev.pts, hp: ev.hp }));
      } else if (ev.kind === "thorn_hit") {
        audio.stopLoop(ev.id);
        audio.triggerFeedback("error");
        say(t("thornHit", state.lang, { dmg: ev.damage }));
      } else if (ev.kind === "thorn_jumped") {
        say(t("thornJumped", state.lang));
      } else if (ev.kind === "plant_wilted" || ev.kind === "thorn_despawn") {
        audio.stopLoop(ev.id);
      } else if (ev.kind === "eat") {
        audio.playBuffer("eat", 0, 0.95, { f: 420, d: 160, fe: 640 });
        say(t("eatDone", state.lang, { health: ev.health }));
      } else if (ev.kind === "eat_failed") {
        audio.triggerFeedback("boundary");
        say(t(ev.reason === "no_plants" ? "eatNoPlants" : "eatFullHealth", state.lang));
      } else if (ev.kind === "time_warning") {
        const sMap = { 120: "2min", 60: "1min", 30: "30sec", 10: "10sec" };
        audio.playBuffer(sMap[ev.seconds], 0, 0.95, { f: 660, d: 200, fe: 880 });
        say(t("warn" + ev.seconds, state.lang));
      } else if (ev.kind === "game_over") {
        audio.stopAllLoops();
        audio.stopAmbience();
        audio.playBuffer(ev.won ? "win" : "game_over", 0, 0.95, { f: ev.won ? 660 : 280, d: 350, fe: ev.won ? 1320 : 120 });
        const prevBest = state.highscores.length ? state.highscores[0].score : -1;
        state.highscores.push({ score: ev.score, mode: engine.mode, difficulty: engine.difficulty, won: ev.won });
        state.highscores.sort((a, b) => b.score - a.score);
        state.highscores = state.highscores.slice(0, 10);
        persist();
        const baseMsg = t(ev.won ? "winMsg" : "gameOverMsg", state.lang, { score: ev.score });
        say(ev.score > prevBest && ev.score > 0 ? `${t("newBest", state.lang)} ${baseMsg}` : baseMsg);
      }
    }

    if (engine && engine.running) {
      for (const ent of engine.entities.values()) {
        audio.updateLoop2d(ent.id, engine.playerX, ent.x);
      }
    }
  }

  function updateHud() {
    if (!engine) return;
    const rem = Math.round(engine.remainingTime);
    const m = String(Math.floor(rem / 60)).padStart(2, "0");
    const s = String(rem % 60).padStart(2, "0");
    document.getElementById("hud-score").textContent = t("hudScore", state.lang, { score: engine.score });
    document.getElementById("hud-health").textContent = t("hudHealth", state.lang, { health: engine.health });
    document.getElementById("hud-time").textContent = t("hudTime", state.lang, { time: `${m}:${s}` });
  }

  function drawTrail() {
    const canvas = document.getElementById("trail-canvas");
    if (!canvas || !engine) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const W = canvas.width;
    const H = canvas.height;
    ctx.fillStyle = "#0d1a13";
    ctx.fillRect(0, 0, W, H);

    ctx.fillStyle = "#1e3a29";
    ctx.fillRect(10, 56, W - 20, 34);

    const tileW = (W - 20) / BOARD_SIZE;
    for (const ent of engine.entities.values()) {
      const cx = 10 + (ent.x + 0.5) * tileW;
      ctx.fillStyle = ent.kind === "golden" ? "#facc15" : ent.kind === "thorn" ? "#ef4444" : "#4ade80";
      ctx.beginPath();
      ctx.arc(cx, 73, ent.kind === "golden" ? 7 : 5, 0, Math.PI * 2);
      ctx.fill();
    }

    const px = 10 + (engine.playerX + 0.5) * tileW;
    const py = engine.isJumping ? 38 : 73;
    ctx.fillStyle = "#38bdf8";
    ctx.beginPath();
    ctx.arc(px, py, 9, 0, Math.PI * 2);
    ctx.fill();
  }

  function announceHint() {
    if (!engine) return;
    const { dx, dist } = engine.nearestPlantHint();
    if (dx === null) say(t("hintNone", state.lang));
    else if (dx === 0) say(t("hintHere", state.lang));
    else if (dx < 0) say(t("hintLeft", state.lang, { dist }));
    else say(t("hintRight", state.lang, { dist }));
  }

  function announceStatus() {
    if (!engine) return;
    const rem = Math.round(engine.remainingTime);
    say(t("statusFull", state.lang, {
      score: engine.score,
      health: engine.health,
      minutes: Math.floor(rem / 60),
      seconds: rem % 60,
    }));
  }

  function runStereoTest() {
    audio.init();
    say(t("stereoStart", state.lang));
    setTimeout(() => {
      say(t("stereoLeft", state.lang));
      audio.playTone(523, 350, "sine", -1, 0.35, 659);
    }, 800);
    setTimeout(() => {
      say(t("stereoCenter", state.lang));
      audio.playTone(523, 350, "sine", 0, 0.35, 659);
    }, 2200);
    setTimeout(() => {
      say(t("stereoRight", state.lang));
      audio.playTone(523, 350, "sine", 1, 0.35, 659);
    }, 3600);
    setTimeout(() => say(t("stereoDone", state.lang)), 4800);
  }

  function bindEvents() {
    document.getElementById("btn-play-classic").addEventListener("click", () => startGame("classic"));
    document.getElementById("btn-play-wilderness").addEventListener("click", () => startGame("wilderness"));
    document.getElementById("btn-difficulty").addEventListener("click", () => {
      state.difficulty = DIFFS[(DIFFS.indexOf(state.difficulty) + 1) % DIFFS.length];
      persist();
      applyLang();
      audio.triggerFeedback("tap");
      say(t("btnDifficulty", state.lang, { difficulty: t("diff_" + state.difficulty, state.lang) }));
    });
    document.getElementById("btn-tutorial").addEventListener("click", () => {
      const panel = document.getElementById("info-panel");
      panel.hidden = false;
      panel.textContent = t("tutorial", state.lang);
      audio.triggerFeedback("tap");
      say(t("tutorial", state.lang));
    });
    document.getElementById("btn-highscores").addEventListener("click", () => {
      const panel = document.getElementById("info-panel");
      panel.hidden = false;
      if (!state.highscores.length) {
        panel.textContent = t("highscoresEmpty", state.lang);
      } else {
        panel.textContent = state.highscores
          .map((h, i) =>
            t("highscoreRow", state.lang, {
              rank: i + 1,
              score: h.score,
              mode: t("mode_" + h.mode, state.lang),
              difficulty: t("diff_" + (h.difficulty || "normal"), state.lang),
              result: t(h.won ? "result_win" : "result_gameover", state.lang),
            })
          )
          .join("\n");
      }
      audio.triggerFeedback("tap");
      say(panel.textContent);
    });
    document.getElementById("btn-lang").addEventListener("click", () => {
      state.lang = state.lang === "de" ? "en" : "de";
      state.langPref = state.lang;
      persist();
      applyLang();
      audio.triggerFeedback("tap");
      say(t("langSwitched", state.lang));
    });
    window.addEventListener("languagechange", () => {
      if (state.langPref === "auto") {
        state.lang = resolveLang("auto");
        applyLang();
      }
    });
    document.getElementById("btn-music").addEventListener("click", () => {
      state.music = !state.music;
      audio.musicEnabled = state.music;
      if (!state.music) audio.stopAmbience();
      persist();
      audio.triggerFeedback("tap");
      say(t(state.music ? "musicOn" : "musicOff", state.lang));
    });
    document.getElementById("btn-stereo").addEventListener("click", runStereoTest);
    document.getElementById("btn-update").addEventListener("click", async () => {
      audio.triggerFeedback("tap");
      say(t("updChecking", state.lang));
      const res = await window.APP_UPDATER.checkForUpdate();
      const panel = document.getElementById("info-panel");
      if (panel) panel.hidden = false;
      if (res.error) {
        if (panel) panel.textContent = t("updError", state.lang);
        say(t("updError", state.lang));
      } else if (res.updateAvailable) {
        const msg = t("updAvailable", state.lang, { version: res.version });
        if (panel) {
          panel.innerHTML = "";
          const a = document.createElement("a");
          a.href = res.downloadUrl;
          a.target = "_blank";
          a.rel = "noopener";
          a.className = "menu-btn primary";
          a.style.display = "block";
          a.textContent = msg;
          panel.appendChild(a);
        }
        say(msg);
      } else {
        const msg = t("updUpToDate", state.lang, { version: window.APP_UPDATER.CURRENT_APP_VERSION });
        if (panel) panel.textContent = msg;
        say(msg);
      }
    });

    document.getElementById("btn-back").addEventListener("click", stopToMenu);
    const btnReportBug = document.getElementById("btn-report-bug");
    if (btnReportBug) {
      btnReportBug.addEventListener("click", async () => {
        audio.triggerFeedback("tap");
        const panel = document.getElementById("info-panel");
        if (!panel) return;
        panel.hidden = false;
        panel.innerHTML = `
          <h3>Fehler / Feedback melden (ohne Anmeldung)</h3>
          <label for="bug-text" style="display:block;margin-bottom:0.4rem;">Was ist passiert oder was kann besser werden?</label>
          <textarea id="bug-text" rows="3" style="width:100%;padding:0.5rem;" placeholder="Kurze Beschreibung..."></textarea>
          <button type="button" id="btn-send-bug" class="menu-btn primary" style="margin-top:0.5rem;">Bericht direkt an Laujus Server senden</button>
        `;
        const sendBtn = document.getElementById("btn-send-bug");
        const txt = document.getElementById("bug-text");
        if (txt) txt.focus();
        if (sendBtn) {
          sendBtn.addEventListener("click", async () => {
            const msg = (txt ? txt.value : "").trim();
            if (!msg) { say("Bitte zuerst eine Beschreibung eingeben."); return; }
            sendBtn.disabled = true;
            try {
              const r = await fetch("https://lauju.185-133-50-189.sslip.io/api/feedback", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                  app: "survive-the-wild",
                  type: "bug_report",
                  title: "Survive The Wild Fehlerbericht",
                  message: msg,
                  platform: "android",
                  version: (window.APP_UPDATER && window.APP_UPDATER.CURRENT_APP_VERSION) || "1.0"
                })
              });
              if (!r.ok) throw new Error("HTTP " + r.status);
              panel.textContent = "Danke! Dein Fehlerbericht wurde direkt auf Laujus Server gespeichert.";
              say("Danke! Dein Fehlerbericht wurde gesendet.");
            } catch (_) {
              sendBtn.disabled = false;
              say("Senden fehlgeschlagen – bitte Internetverbindung prüfen.");
            }
          });
        }
      });
    }
    document.getElementById("btn-pause").addEventListener("click", () => {
      if (!engine) return;
      const p = engine.togglePause();
      applyLang();
      say(t(p ? "paused" : "resumed", state.lang));
    });
    document.getElementById("btn-left").addEventListener("click", () => engine && handleEvents(engine.move(-1)));
    document.getElementById("btn-right").addEventListener("click", () => engine && handleEvents(engine.move(1)));
    document.getElementById("btn-sprint-left").addEventListener("click", () => {
      if (!engine) return;
      for (let i = 0; i < 3; i++) handleEvents(engine.move(-1));
    });
    document.getElementById("btn-sprint-right").addEventListener("click", () => {
      if (!engine) return;
      for (let i = 0; i < 3; i++) handleEvents(engine.move(1));
    });
    document.getElementById("btn-jump").addEventListener("click", () => engine && handleEvents(engine.startJump()));
    document.getElementById("btn-eat").addEventListener("click", () => engine && handleEvents(engine.eat()));
    document.getElementById("btn-hint").addEventListener("click", announceHint);
    document.getElementById("btn-status").addEventListener("click", announceStatus);

    document.addEventListener("keydown", (e) => {
      if (!engine || !engine.running) return;
      if (e.key === "ArrowLeft") handleEvents(engine.move(-1));
      else if (e.key === "ArrowRight") handleEvents(engine.move(1));
      else if (e.key === "ArrowUp") handleEvents(engine.startJump());
      else if (e.key === "e" || e.key === "E" || e.key === "Control") handleEvents(engine.eat());
      else if (e.key === "d" || e.key === "D") announceHint();
      else if (e.key === "s" || e.key === "S" || e.key === "h" || e.key === "H") announceStatus();
      else if (e.key === "Escape") stopToMenu();
    });
  }

  if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => navigator.serviceWorker.register("sw.js").catch(() => {}));
  }

  applyLang();
  bindEvents();
})();
