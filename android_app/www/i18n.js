/* Bilingual i18n (German & English) for Survive The Wild Classic Android */
(function (root) {
  const TRANSLATIONS = {
    de: {
      appTitle: "Survive The Wild Classic",
      badgeVersion: "v1.0 • DE / EN",
      btnLang: "Sprache auf Englisch wechseln",
      btnStereo: "Stereo-Kopfhörertest starten",
      btnMusic: "Musik ein- oder ausschalten",
      btnUpdate: "Nach Updates suchen",
      updChecking: "Suche auf GitHub nach Updates...",
      updUpToDate: "Aktuellste Version {version} installiert.",
      updAvailable: "Neues Update {version} verfügbar! Tippe hier zum Herunterladen der APK.",
      updError: "Update-Prüfung fehlgeschlagen.",
      menuHeading: "Hauptmenü",
      btnClassic: "Klassik-Modus starten (5 Min. Original)",
      btnWilderness: "Wildnis-Modus starten (Gefahren & Goldkräuter)",
      btnDifficulty: "Schwierigkeitsgrad: {difficulty}",
      btnTutorial: "Anleitung anhören",
      btnHighscores: "Bestenliste",
      diff_easy: "Leicht",
      diff_normal: "Normal",
      diff_hard: "Schwer",
      langSwitched: "Sprache auf Deutsch umgestellt.",
      musicOn: "Musik eingeschaltet.",
      musicOff: "Musik ausgeschaltet.",
      stereoStart: "Stereo-Test: Zuerst links, dann Mitte, dann rechts.",
      stereoLeft: "Linker Kanal.",
      stereoCenter: "Mitte.",
      stereoRight: "Rechter Kanal.",
      stereoDone: "Stereo-Test abgeschlossen.",
      tutorial:
        "Willkommen bei Survive The Wild Classic! Du läufst auf einem 50 Felder breiten Waldweg. Höre mit Kopfhörern, ob Pflanzen links oder rechts erscheinen. Nutze die großen Richtungstasten Links und Rechts, Springen zum Überqueren von Dornenbüschen, und Essen, um eine Pflanze für 5 Gesundheit zu verzehren. Tippe auf Hinweis für die Richtung zur nächsten Pflanze.",
      highscoresEmpty: "Noch keine Rekorde gespeichert.",
      highscoreRow: "Platz {rank}: {score} Punkte ({mode}, {difficulty}, {result})",
      mode_classic: "Klassik",
      mode_wilderness: "Wildnis",
      result_win: "Sieg",
      result_gameover: "Vorbei",
      btnBack: "Zurück zum Menü",
      btnPause: "Pause",
      btnResume: "Weiter",
      btnLeft: "Links gehen",
      btnRight: "Rechts gehen",
      btnSprintLeft: "Links sprinten",
      btnSprintRight: "Rechts sprinten",
      btnJump: "Springen",
      btnEat: "Pflanze essen (+5 Gesundheit)",
      btnHint: "Richtungshinweis zur nächsten Pflanze",
      btnStatus: "Status ansagen (Punkte, Gesundheit, Zeit)",
      gameStartClassic: "Klassik-Modus gestartet! Sammle Pflanzen und überlebe 5 Minuten!",
      gameStartWilderness: "Wildnis-Modus gestartet! Achte auf Dornenbüsche und Goldkräuter!",
      hudScore: "Punkte: {score}",
      hudHealth: "Gesundheit: {health}%",
      hudTime: "Zeit: {time}",
      statusFull: "Punkte {score}, Gesundheit {health} Prozent, Restzeit {minutes} Minuten {seconds} Sekunden.",
      paused: "Spiel pausiert.",
      resumed: "Spiel fortgesetzt.",
      hintNone: "Gerade keine Pflanze auf dem Weg.",
      hintLeft: "Nächste Pflanze {dist} Schritte links.",
      hintRight: "Nächste Pflanze {dist} Schritte rechts.",
      hintHere: "Pflanze direkt bei dir!",
      goldenPickup: "Goldkraut! Plus {pts} Punkte und {hp} Gesundheit!",
      comboBonus: "Kombo mal {combo}!",
      thornHit: "Autsch! Dornenbusch! Minus {dmg} Gesundheit.",
      thornJumped: "Über Dornenbusch gesprungen!",
      eatNoPlants: "Keine Pflanzen zum Essen übrig.",
      eatFullHealth: "Gesundheit ist bereits voll.",
      eatDone: "Pflanze gegessen. Gesundheit {health} Prozent.",
      wallLeft: "Linker Rand.",
      wallRight: "Rechter Rand.",
      warn120: "Noch 2 Minuten!",
      warn60: "Noch 1 Minute!",
      warn30: "Noch 30 Sekunden!",
      warn10: "Noch 10 Sekunden!",
      winMsg: "Glückwunsch! Du hast die Wildnis überlebt! Endstand: {score} Punkte.",
      gameOverMsg: "Spiel vorbei! Dein Punktestand war {score}.",
      newBest: "Neuer Rekord!",
    },
    en: {
      appTitle: "Survive The Wild Classic",
      badgeVersion: "v1.0 • EN / DE",
      btnLang: "Switch language to German",
      btnStereo: "Start stereo headphone test",
      btnMusic: "Toggle music",
      btnUpdate: "Check for updates",
      updChecking: "Checking GitHub for updates...",
      updUpToDate: "Already on latest version {version}.",
      updAvailable: "New update {version} available! Tap here to download the APK.",
      updError: "Update check failed.",
      menuHeading: "Main Menu",
      btnClassic: "Start Classic Mode (Original 5 Min.)",
      btnWilderness: "Start Wilderness Mode (Hazards & Golden Herbs)",
      btnDifficulty: "Difficulty: {difficulty}",
      btnTutorial: "Listen to Tutorial",
      btnHighscores: "Highscores",
      diff_easy: "Easy",
      diff_normal: "Normal",
      diff_hard: "Hard",
      langSwitched: "Language switched to English.",
      musicOn: "Music turned on.",
      musicOff: "Music turned off.",
      stereoStart: "Stereo test: first left, then center, then right.",
      stereoLeft: "Left channel.",
      stereoCenter: "Center.",
      stereoRight: "Right channel.",
      stereoDone: "Stereo test complete.",
      tutorial:
        "Welcome to Survive The Wild Classic! You walk along a 50-tile forest trail. Use headphones to hear plants spawning to your left or right. Use the large Left and Right buttons to move, Jump to leap over thorn bushes, and Eat to consume a plant for 5 health. Tap Hint to hear the direction to the nearest plant.",
      highscoresEmpty: "No highscores saved yet.",
      highscoreRow: "Rank {rank}: {score} points ({mode}, {difficulty}, {result})",
      mode_classic: "Classic",
      mode_wilderness: "Wilderness",
      result_win: "Win",
      result_gameover: "Game Over",
      btnBack: "Back to Menu",
      btnPause: "Pause",
      btnResume: "Resume",
      btnLeft: "Move Left",
      btnRight: "Move Right",
      btnSprintLeft: "Sprint Left",
      btnSprintRight: "Sprint Right",
      btnJump: "Jump",
      btnEat: "Eat Plant (+5 Health)",
      btnHint: "Direction Hint to Nearest Plant",
      btnStatus: "Announce Status (Score, Health, Time)",
      gameStartClassic: "Classic Mode started! Collect plants and survive 5 minutes!",
      gameStartWilderness: "Wilderness Mode started! Watch out for thorn bushes and golden herbs!",
      hudScore: "Score: {score}",
      hudHealth: "Health: {health}%",
      hudTime: "Time: {time}",
      statusFull: "Score {score}, health {health} percent, time left {minutes} minutes {seconds} seconds.",
      paused: "Game paused.",
      resumed: "Game resumed.",
      hintNone: "No plants on the trail right now.",
      hintLeft: "Nearest plant {dist} steps to the left.",
      hintRight: "Nearest plant {dist} steps to the right.",
      hintHere: "A plant is right at your position!",
      goldenPickup: "Golden herb! Plus {pts} points and {hp} health!",
      comboBonus: "Combo times {combo}!",
      thornHit: "Ouch! Hit a thorn bush! Minus {dmg} health.",
      thornJumped: "Jumped over thorn bush!",
      eatNoPlants: "No plants left to eat.",
      eatFullHealth: "Health is already full.",
      eatDone: "Ate a plant. Health {health} percent.",
      wallLeft: "Left edge.",
      wallRight: "Right edge.",
      warn120: "2 minutes remaining!",
      warn60: "1 minute remaining!",
      warn30: "30 seconds remaining!",
      warn10: "10 seconds remaining!",
      winMsg: "Congratulations! You survived the wild! Final score: {score}.",
      gameOverMsg: "Game over! Your score was {score}.",
      newBest: "New highscore!",
    },
  };

  function t(key, lang, params) {
    const code = TRANSLATIONS[lang] ? lang : "de";
    let str = TRANSLATIONS[code][key] || TRANSLATIONS.en[key] || key;
    if (params) {
      for (const [k, v] of Object.entries(params)) {
        str = str.replace(new RegExp("\\{" + k + "\\}", "g"), String(v));
      }
    }
    return str;
  }

  function detectSystemLang(overrideLang) {
    const raw =
      overrideLang ||
      (typeof navigator !== "undefined" &&
        ((navigator.languages && navigator.languages[0]) || navigator.language)) ||
      "en";
    return String(raw).toLowerCase().startsWith("de") ? "de" : "en";
  }

  function resolveLang(pref, overrideLang) {
    if (pref === "de" || pref === "en") return pref;
    return detectSystemLang(overrideLang);
  }

  const api = { TRANSLATIONS, t, detectSystemLang, resolveLang };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.STW_I18N = api;
})(typeof window !== "undefined" ? window : globalThis);
