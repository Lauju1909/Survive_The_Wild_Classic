const assert = require("assert");
const { TRANSLATIONS, t } = require("./www/i18n.js");
const { BOARD_SIZE, CLASSIC_WIN_SCORE, SurviveEngine } = require("./www/game_engine.js");
const { AriaQueue } = require("./www/audio_engine.js");

// 1. Bilingual i18n parity
const deKeys = Object.keys(TRANSLATIONS.de).sort();
const enKeys = Object.keys(TRANSLATIONS.en).sort();
assert.deepStrictEqual(deKeys, enKeys, "DE and EN keys must match 100%");
assert(t("btnClassic", "de").includes("Klassik"));
assert(t("btnClassic", "en").includes("Classic"));

// 2. Movement & walls
const eng = new SurviveEngine("classic", "normal", () => 0.5);
for (let i = 0; i < 24; i++) eng.move(-1);
assert.strictEqual(eng.playerX, 0);
assert.strictEqual(eng.move(-1)[0].kind, "wall");
for (let i = 0; i < BOARD_SIZE - 1; i++) eng.move(1);
assert.strictEqual(eng.playerX, BOARD_SIZE - 1);
assert.strictEqual(eng.move(1)[0].kind, "wall");

// 3. Pickup & Eat
const eng2 = new SurviveEngine("classic", "normal", () => 0.5);
eng2.spawnEntity(eng2.playerX + 1, "plant");
const pick = eng2.move(1);
assert(pick.some((e) => e.kind === "pickup"));
assert.strictEqual(eng2.score, 1);
eng2.update(10);
assert.strictEqual(eng2.health, 90);
const eaten = eng2.eat();
assert.strictEqual(eaten[0].kind, "eat");
assert.strictEqual(eng2.health, 95);
assert.strictEqual(eng2.score, 0);

// 4. Wilderness thorn jump & hit & golden herb
const wild = new SurviveEngine("wilderness", "normal", () => 0.5);
wild.spawnEntity(wild.playerX + 1, "thorn");
wild.startJump();
assert(wild.move(1).some((e) => e.kind === "thorn_jumped"));
wild.move(1);
wild.update(0.5);
assert(!wild.isJumping);
assert(wild.move(-1).some((e) => e.kind === "thorn_hit"));
assert(wild.health < 100);

// 5. Classic 5-min countdown & win
const winEng = new SurviveEngine("classic", "normal", () => 0.5);
winEng.score = CLASSIC_WIN_SCORE;
const warns = [];
for (let s = 0; s < 300; s++) {
  winEng.health = 100;
  for (const e of winEng.update(1)) {
    if (e.kind === "time_warning") warns.push(e.seconds);
  }
}
assert.deepStrictEqual(warns, [120, 60, 30, 10]);
assert.strictEqual(winEng.running, false);
assert.strictEqual(winEng.won, true);

// 6. AriaQueue headless safety
const aq = new AriaQueue("sr-announcer");
aq.announce("Test message", "assertive");

console.log("ALL SURVIVE THE WILD ANDROID TESTS PASSED!");

// Updater check
const upd = require('./www/updater.js');
assert(upd.isNewer('1.0.1', '1.0.0') === true);
assert(upd.isNewer('1.0.0', '1.0.0') === false);
assert(upd.extractApkAsset({ assets: [{ name: 'test.apk', browser_download_url: 'https://ex/a.apk' }] }) === 'https://ex/a.apk');

// Auto system language detection check
const { detectSystemLang, resolveLang } = require('./www/i18n.js');
assert.strictEqual(detectSystemLang('de-DE'), 'de');
assert.strictEqual(detectSystemLang('de-AT'), 'de');
assert.strictEqual(detectSystemLang('en-US'), 'en');
assert.strictEqual(detectSystemLang('fr-FR'), 'en');
assert.strictEqual(resolveLang('auto', 'en-GB'), 'en');
assert.strictEqual(resolveLang('auto', 'de-CH'), 'de');
assert.strictEqual(resolveLang('de', 'en-US'), 'de');
