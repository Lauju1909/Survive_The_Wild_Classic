# Survive The Wild Classic (DE / EN — Windows, Linux & Android)

Moderne, barrierefreie Neuauflage des MIT-lizenzierten Audiospiels **Survive The Wild** (Original von Sam Tupy in `samtupy/legacy_games`), vollständig zweisprachig (**Deutsch & Englisch**) und verfügbar für **Windows, Linux und Android (TalkBack-optimiert)**.

## Features
- **Klassik-Modus:** Originalgetreues 5-Minuten-Survival auf einem 50-Felder-Waldweg (Pflanzen sammeln, essen für +5 Gesundheit, Countdown-Warnungen bei 2 Min / 1 Min / 30 Sek / 10 Sek, Ziel: 150 Punkte).
- **Wildnis-Modus (Erweitert):** Behebt das ungenutzte Verwelken-System (`plant.act()`) des Originals und ergänzt **Goldkräuter** (+3 Punkte, +10 Gesundheit), **Dornenbüsche** (per Sprung überwindbar), **Kombo-Bonus** und 3 Schwierigkeitsgrade (Leicht / Normal / Schwer).
- **Echtes 2D-Stereo-Panning** mit allen 30 originalen MIT-`.ogg`-Sounds.
- **Plattform-Trennung:**
  - **Windows & Linux (`desktop/`):** Native Python/Pygame-Anwendung mit `prism.dll` / `Tolk.dll` / `speech-dispatcher` (NVDA, JAWS, Orca) und visueller Zuschauer-Ansicht.
  - **Android (`android_app/`):** 100 % TalkBack-optimierte Capacitor-App mit `AriaQueue`, `StereoPannerNode`, großem Touchpad, Vibration und Offline-Service-Worker (`sw.js`).

## Starten & Bauen
- **Desktop (Windows/Linux):** `cd desktop && pip install -r requirements.txt && python main.py`
- **Windows EXE bauen:** `cd desktop && .\build_windows.ps1`
- **Linux Binary bauen:** `cd desktop && ./build_linux.sh`
- **Android testen & synchronisieren:** `cd android_app && npm install && npm test && npx cap sync android`
