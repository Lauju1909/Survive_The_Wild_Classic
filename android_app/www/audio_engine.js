/* TalkBack-optimized AriaQueue + AccessibleFeedback + Web Audio StereoPanner Engine */
(function (root) {
  class AriaQueue {
    constructor(liveRegionId = "sr-announcer") {
      this.queue = [];
      this.isSpeaking = false;
      this.liveRegionId = liveRegionId;
    }
    announce(text, priority = "assertive") {
      if (!text) return;
      if (priority === "assertive") {
        this.queue = [{ text, priority }];
        this.isSpeaking = false;
        this.processNext();
        return;
      }
      this.queue.push({ text, priority });
      if (!this.isSpeaking) this.processNext();
    }
    processNext() {
      if (this.queue.length === 0) {
        this.isSpeaking = false;
        return;
      }
      this.isSpeaking = true;
      const { text, priority } = this.queue.shift();
      const region = typeof document !== "undefined" ? document.getElementById(this.liveRegionId) : null;
      if (region) {
        region.setAttribute("aria-live", priority);
        region.textContent = "";
        setTimeout(() => {
          region.textContent = text;
          const wait = Math.max(900, Math.min(3500, text.length * 45));
          setTimeout(() => this.processNext(), wait);
        }, 40);
      } else {
        this.isSpeaking = false;
      }
    }
  }

  class AccessibleAudioEngine {
    constructor() {
      this.ctx = null;
      this.musicEnabled = true;
      this.buffers = new Map();
      this.loops = new Map();
      this.ambienceNode = null;
      this.musicNode = null;
    }

    init() {
      if (!this.ctx && typeof window !== "undefined") {
        const AC = window.AudioContext || window.webkitAudioContext;
        if (AC) this.ctx = new AC();
      }
      if (this.ctx && this.ctx.state === "suspended") {
        this.ctx.resume().catch(() => {});
      }
    }

    vibrate(pattern) {
      if (typeof navigator !== "undefined" && typeof navigator.vibrate === "function") {
        try {
          navigator.vibrate(pattern);
        } catch (_) {}
      }
    }

    async loadSound(key, url) {
      if (!this.ctx || this.buffers.has(key)) return;
      try {
        const res = await fetch(url);
        if (!res.ok) return;
        const arr = await res.arrayBuffer();
        const buf = await this.ctx.decodeAudioData(arr);
        this.buffers.set(key, buf);
      } catch (_) {}
    }

    preloadDefaults() {
      this.init();
      const files = [
        "ambience", "music", "eat", "game_over", "jump", "land", "now", "pickup",
        "plant", "wall", "win", "2min", "1min", "30sec", "10sec",
        "step/1", "step/2", "step/3", "step/4", "step/5", "step/6",
      ];
      files.forEach((f) => this.loadSound(f, `assets/sounds/${f}.ogg`));
    }

    _connectPan(node, panVal, gainVal) {
      const gain = this.ctx.createGain();
      gain.gain.setValueAtTime(Math.max(0.001, gainVal), this.ctx.currentTime);
      node.connect(gain);
      const p = Math.max(-1, Math.min(1, panVal));
      if (typeof this.ctx.createStereoPanner === "function") {
        const panner = this.ctx.createStereoPanner();
        panner.pan.setValueAtTime(p, this.ctx.currentTime);
        gain.connect(panner);
        panner.connect(this.ctx.destination);
        return { gain, panner };
      }
      gain.connect(this.ctx.destination);
      return { gain, panner: null };
    }

    playTone(freq, durationMs = 90, type = "sine", pan = 0, vol = 0.25, freqEnd = null) {
      this.init();
      if (!this.ctx) return;
      try {
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();
        const now = this.ctx.currentTime;
        const dur = durationMs / 1000;
        osc.type = type;
        osc.frequency.setValueAtTime(freq, now);
        if (freqEnd) osc.frequency.exponentialRampToValueAtTime(freqEnd, now + dur);
        gain.gain.setValueAtTime(0.001, now);
        gain.gain.exponentialRampToValueAtTime(vol, now + 0.01);
        gain.gain.exponentialRampToValueAtTime(0.001, now + dur);
        osc.connect(gain);
        if (typeof this.ctx.createStereoPanner === "function") {
          const panner = this.ctx.createStereoPanner();
          panner.pan.setValueAtTime(Math.max(-1, Math.min(1, pan)), now);
          gain.connect(panner);
          panner.connect(this.ctx.destination);
        } else {
          gain.connect(this.ctx.destination);
        }
        osc.start(now);
        osc.stop(now + dur + 0.02);
      } catch (_) {}
    }

    triggerFeedback(kind) {
      if (kind === "tap") {
        this.vibrate(12);
        this.playTone(760, 35, "sine", 0, 0.2);
      } else if (kind === "boundary") {
        this.vibrate([25, 40, 25]);
        this.playTone(170, 110, "triangle", 0, 0.28, 120);
      } else if (kind === "success") {
        this.vibrate([15, 30, 25]);
        this.playTone(880, 140, "sine", 0, 0.28, 1320);
      } else if (kind === "error") {
        this.vibrate([50, 40, 50]);
        this.playTone(190, 180, "sawtooth", 0, 0.3, 90);
      }
    }

    playBuffer(key, pan = 0, vol = 0.85, fallbackTone = null) {
      this.init();
      if (!this.ctx) return;
      const buf = this.buffers.get(key);
      if (buf) {
        try {
          const src = this.ctx.createBufferSource();
          src.buffer = buf;
          this._connectPan(src, pan, vol);
          src.start();
          return;
        } catch (_) {}
      }
      if (fallbackTone) {
        this.playTone(fallbackTone.f, fallbackTone.d, fallbackTone.t || "sine", pan, vol * 0.35, fallbackTone.fe || null);
      }
    }

    startLoop2d(id, kind, listenerX, sourceX) {
      this.init();
      if (!this.ctx) return;
      this.stopLoop(id);
      const dx = sourceX - listenerX;
      const pan = Math.max(-1, Math.min(1, dx / 12));
      const vol = Math.max(0.06, 1 - Math.abs(dx) / 22) * 0.45;
      const buf = kind === "plant" ? this.buffers.get("plant") : null;
      if (buf) {
        try {
          const src = this.ctx.createBufferSource();
          src.buffer = buf;
          src.loop = true;
          const nodes = this._connectPan(src, pan, vol);
          src.start();
          this.loops.set(id, { src, ...nodes });
          return;
        } catch (_) {}
      }
      // Procedural beacon fallback (golden / thorn / offline)
      const interval = setInterval(() => {
        const entry = this.loops.get(id);
        if (!entry) return;
        if (kind === "golden") this.playTone(1046, 120, "sine", entry.pan, entry.vol * 0.6, 1318);
        else if (kind === "thorn") this.playTone(145, 160, "sawtooth", entry.pan, entry.vol * 0.55, 110);
        else this.playTone(540, 90, "triangle", entry.pan, entry.vol * 0.5);
      }, kind === "thorn" ? 650 : 900);
      this.loops.set(id, { interval, pan, vol });
    }

    updateLoop2d(id, listenerX, sourceX) {
      const entry = this.loops.get(id);
      if (!entry) return;
      const dx = sourceX - listenerX;
      const pan = Math.max(-1, Math.min(1, dx / 12));
      const vol = Math.max(0.06, 1 - Math.abs(dx) / 22) * 0.45;
      entry.pan = pan;
      entry.vol = vol;
      if (this.ctx && entry.gain) {
        entry.gain.gain.setValueAtTime(Math.max(0.001, vol), this.ctx.currentTime);
      }
      if (this.ctx && entry.panner) {
        entry.panner.pan.setValueAtTime(pan, this.ctx.currentTime);
      }
    }

    stopLoop(id) {
      const entry = this.loops.get(id);
      if (!entry) return;
      if (entry.src) {
        try {
          entry.src.stop();
        } catch (_) {}
      }
      if (entry.interval) clearInterval(entry.interval);
      this.loops.delete(id);
    }

    stopAllLoops() {
      for (const id of Array.from(this.loops.keys())) this.stopLoop(id);
    }

    startAmbience() {
      this.init();
      this.stopAmbience();
      if (!this.ctx) return;
      const amb = this.buffers.get("ambience");
      if (amb) {
        try {
          const src = this.ctx.createBufferSource();
          src.buffer = amb;
          src.loop = true;
          this._connectPan(src, 0, 0.25);
          src.start();
          this.ambienceNode = src;
        } catch (_) {}
      }
      if (this.musicEnabled && this.buffers.has("music")) {
        try {
          const src = this.ctx.createBufferSource();
          src.buffer = this.buffers.get("music");
          src.loop = true;
          this._connectPan(src, 0, 0.16);
          src.start();
          this.musicNode = src;
        } catch (_) {}
      }
    }

    stopAmbience() {
      for (const prop of ["ambienceNode", "musicNode"]) {
        if (this[prop]) {
          try {
            this[prop].stop();
          } catch (_) {}
          this[prop] = null;
        }
      }
    }
  }

  const api = { AriaQueue, AccessibleAudioEngine };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.STW_AUDIO = api;
})(typeof window !== "undefined" ? window : globalThis);
