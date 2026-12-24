"""Bilingual localization (German & English) for Survive The Wild Classic."""

from typing import Dict

SUPPORTED_LANGUAGES = ("de", "en")

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "de": {
        "app_title": "Survive The Wild Classic",
        "welcome_logo": "Survive The Wild Classic. Drücke Enter zum Überspringen.",
        "main_menu_title": "Hauptmenü. Nutze Pfeil hoch und runter, Enter zum Auswählen, L zum Sprache wechseln.",
        "menu_play_classic": "Spiel starten: Klassik-Modus (Original 5 Minuten)",
        "menu_play_wilderness": "Spiel starten: Wildnis-Modus (Erweitert mit Gefahren & Goldkräutern)",
        "menu_difficulty": "Schwierigkeitsgrad: {difficulty}",
        "menu_speaker_test": "Lautsprecher- und Stereo-Test",
        "menu_tutorial": "Anleitung anhören",
        "menu_highscores": "Bestenliste anzeigen",
        "menu_language": "Sprache: Deutsch (Enter zum Wechseln auf Englisch)",
        "menu_music": "Musik: {state}",
        "menu_update": "Nach Updates suchen (v{version})",
        "menu_exit": "Beenden",
        "upd_checking": "Suche auf GitHub nach Updates...",
        "upd_uptodate": "Du nutzt bereits die aktuellste Version {version}. Drücke Enter.",
        "upd_available": "Update verfügbar: Version {version}! Drücke Enter zum Herunterladen und Installieren oder Escape zum Abbrechen.",
        "upd_downloading": "Lade Update Version {version} herunter...",
        "upd_done": "Update gespeichert: {path}. Drücke Enter.",
        "upd_error": "Update-Prüfung fehlgeschlagen ({err}). Drücke Enter.",
        "on": "An",
        "off": "Aus",
        "diff_easy": "Leicht",
        "diff_normal": "Normal",
        "diff_hard": "Schwer",
        "lang_switched": "Sprache auf Deutsch umgestellt.",
        "music_toggled": "Musik {state}.",
        "speaker_test_start": "Stereo-Test gestartet. Du hörst erst links, dann Mitte, dann rechts. Drücke Enter zum Beenden.",
        "speaker_left": "Linker Kanal.",
        "speaker_center": "Mitte.",
        "speaker_right": "Rechter Kanal.",
        "speaker_test_done": "Stereo-Test beendet.",
        "tutorial_text": (
            "Willkommen bei Survive The Wild Classic! "
            "Du befindest dich auf einem 50 Felder breiten Waldweg. "
            "Lausche über Kopfhörer, wo Pflanzen links oder rechts von dir erscheinen. "
            "Bewege dich mit Pfeil links und rechts, oder halte Leertaste gedrückt zum Sprinten. "
            "Mit Pfeil hoch springst du – im Wildnis-Modus kannst du so über Dornenbüsche springen. "
            "Deine Gesundheit sinkt jede Sekunde um eins. Drücke Strg oder E, um eine gesammelte Pflanze zu essen und 5 Gesundheit wiederherzustellen. "
            "Drücke S für Punkte, H für Gesundheit, T für Restzeit, D für Richtungshinweis zur nächsten Pflanze, P für Pause und Escape zum Abbrechen. "
            "Im Klassik-Modus gewinnst du mit mindestens 150 Punkten oder indem du 5 Minuten durchhältst! Drücke Enter zum Fortfahren."
        ),
        "highscores_empty": "Noch keine Einträge in der Bestenliste. Drücke Enter zum Zurückkehren.",
        "highscores_header": "Bestenliste. {entries} Drücke Enter zum Zurückkehren.",
        "highscore_entry": "Platz {rank}: {score} Punkte im {mode} auf {difficulty} ({result}).",
        "mode_classic": "Klassik-Modus",
        "mode_wilderness": "Wildnis-Modus",
        "result_win": "Sieg",
        "result_gameover": "Vorbei",
        "game_start_classic": "Klassik-Modus gestartet! Sammle Pflanzen, überlebe 5 Minuten und erreiche 150 Punkte!",
        "game_start_wilderness": "Wildnis-Modus gestartet! Achte auf Dornenbüsche, Goldkräuter und verwelkende Pflanzen!",
        "status_score": "Aktuelle Punkte: {score}",
        "status_health": "Gesundheit: {health} Prozent",
        "status_time": "Verbleibende Zeit: {minutes} Minuten und {seconds} Sekunden",
        "status_time_sec": "Verbleibende Zeit: {seconds} Sekunden",
        "status_paused": "Pausiert. Drücke P zum Weiterspielen oder Escape zum Beenden.",
        "status_resumed": "Weiter geht es!",
        "hint_none": "Momentan keine Pflanze auf dem Feld.",
        "hint_left": "Nächste Pflanze {dist} Schritte links.",
        "hint_right": "Nächste Pflanze {dist} Schritte rechts.",
        "hint_here": "Eine Pflanze ist direkt bei dir!",
        "golden_pickup": "Goldkraut! Plus {pts} Punkte und {hp} Gesundheit!",
        "combo_bonus": "Kombo mal {combo}!",
        "thorn_hit": "Autsch! In einen Dornenbusch gelaufen. Minus {dmg} Gesundheit.",
        "thorn_jumped": "Über den Dornenbusch gesprungen!",
        "plant_wilted": "Eine Pflanze ist verwelkt!",
        "eat_no_plants": "Keine Pflanzen zum Essen übrig!",
        "eat_full_health": "Gesundheit ist bereits voll.",
        "eat_done": "Pflanze gegessen. Gesundheit {health}.",
        "wall_left": "Linker Rand.",
        "wall_right": "Rechter Rand.",
        "warn_2min": "Noch 2 Minuten!",
        "warn_1min": "Noch 1 Minute!",
        "warn_30sec": "Noch 30 Sekunden!",
        "warn_10sec": "Noch 10 Sekunden!",
        "win_message": "Glückwunsch, du hast die Wildnis überlebt! Endstand: {score} Punkte. Drücke Enter.",
        "gameover_message": "Spiel vorbei! Dein Punktestand war {score}. Drücke Enter.",
        "new_highscore": "Neuer Rekord!",
        "goodbye": "Auf Wiedersehen!",
        "hud_controls": "Links/Rechts: Gehen | Leertaste+Pfeil: Sprint | Hoch: Springen | E/Strg: Essen | D: Hinweis | S/H/T: Status | P: Pause | L: Sprache",
    },
    "en": {
        "app_title": "Survive The Wild Classic",
        "welcome_logo": "Survive The Wild Classic. Press Enter to skip.",
        "main_menu_title": "Main menu. Use Up and Down arrows, Enter to select, L to switch language.",
        "menu_play_classic": "Start Game: Classic Mode (Original 5 Minutes)",
        "menu_play_wilderness": "Start Game: Wilderness Mode (Enhanced with Hazards & Golden Herbs)",
        "menu_difficulty": "Difficulty: {difficulty}",
        "menu_speaker_test": "Speaker and Stereo Test",
        "menu_tutorial": "Listen to Tutorial",
        "menu_highscores": "View Highscores",
        "menu_language": "Language: English (Press Enter to switch to German)",
        "menu_music": "Music: {state}",
        "menu_update": "Check for Updates (v{version})",
        "menu_exit": "Exit",
        "upd_checking": "Checking GitHub for updates...",
        "upd_uptodate": "You are already running the latest version {version}. Press Enter.",
        "upd_available": "Update available: Version {version}! Press Enter to download and install, or Escape to cancel.",
        "upd_downloading": "Downloading update version {version}...",
        "upd_done": "Update saved to {path}. Press Enter.",
        "upd_error": "Update check failed ({err}). Press Enter.",
        "on": "On",
        "off": "Off",
        "diff_easy": "Easy",
        "diff_normal": "Normal",
        "diff_hard": "Hard",
        "lang_switched": "Language switched to English.",
        "music_toggled": "Music {state}.",
        "speaker_test_start": "Stereo test started. You will hear left, then center, then right. Press Enter to finish.",
        "speaker_left": "Left channel.",
        "speaker_center": "Center.",
        "speaker_right": "Right channel.",
        "speaker_test_done": "Stereo test finished.",
        "tutorial_text": (
            "Welcome to Survive The Wild Classic! "
            "You are on a 50-tile forest trail. "
            "Listen with headphones to locate plants spawning to your left or right. "
            "Move with Left and Right arrows, or hold Space to sprint. "
            "Press Up to jump — in Wilderness Mode this lets you leap over thorn bushes. "
            "Your health drops by one every second. Press Control or E to eat a collected plant and restore 5 health. "
            "Press S for score, H for health, T for remaining time, D for direction hint to the nearest plant, P to pause, and Escape to quit. "
            "In Classic Mode, win by reaching 150 points or surviving all 5 minutes! Press Enter to continue."
        ),
        "highscores_empty": "No highscores recorded yet. Press Enter to return.",
        "highscores_header": "Highscores. {entries} Press Enter to return.",
        "highscore_entry": "Rank {rank}: {score} points in {mode} on {difficulty} ({result}).",
        "mode_classic": "Classic Mode",
        "mode_wilderness": "Wilderness Mode",
        "result_win": "Win",
        "result_gameover": "Game Over",
        "game_start_classic": "Classic Mode started! Collect plants, survive 5 minutes, and aim for 150 points!",
        "game_start_wilderness": "Wilderness Mode started! Watch out for thorn bushes, golden herbs, and wilting plants!",
        "status_score": "Current score: {score}",
        "status_health": "Health: {health} percent",
        "status_time": "Time remaining: {minutes} minutes and {seconds} seconds",
        "status_time_sec": "Time remaining: {seconds} seconds",
        "status_paused": "Paused. Press P to resume or Escape to quit.",
        "status_resumed": "Resuming game!",
        "hint_none": "No plants on the trail right now.",
        "hint_left": "Nearest plant is {dist} steps to the left.",
        "hint_right": "Nearest plant is {dist} steps to the right.",
        "hint_here": "A plant is right at your position!",
        "golden_pickup": "Golden herb! Plus {pts} points and {hp} health!",
        "combo_bonus": "Combo times {combo}!",
        "thorn_hit": "Ouch! Hit a thorn bush. Minus {dmg} health.",
        "thorn_jumped": "Jumped over the thorn bush!",
        "plant_wilted": "A plant wilted!",
        "eat_no_plants": "No plants left to eat!",
        "eat_full_health": "Health is already full.",
        "eat_done": "Ate a plant. Health {health}.",
        "wall_left": "Left edge.",
        "wall_right": "Right edge.",
        "warn_2min": "2 minutes remaining!",
        "warn_1min": "1 minute remaining!",
        "warn_30sec": "30 seconds remaining!",
        "warn_10sec": "10 seconds remaining!",
        "win_message": "Congratulations, you survived the wild! Final score: {score}. Press Enter.",
        "gameover_message": "Game over! Your score was {score}. Press Enter.",
        "new_highscore": "New highscore!",
        "goodbye": "Goodbye!",
        "hud_controls": "Left/Right: Walk | Space+Arrow: Sprint | Up: Jump | E/Ctrl: Eat | D: Hint | S/H/T: Status | P: Pause | L: Language",
    },
}


def t(key: str, lang: str = "de", **kwargs) -> str:
    """Translate a key into the requested language with safe fallback."""
    lang_code = lang if lang in TRANSLATIONS else "de"
    text = TRANSLATIONS[lang_code].get(key) or TRANSLATIONS["en"].get(key) or key
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text
