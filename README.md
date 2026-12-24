# 🌿 Survive The Wild Classic (DE / EN — Windows, Linux & Android)

> **Original-Autor & Credits / Original Author & Credits:**
> Dieses Projekt ist eine moderne, barrierefreie Neuauflage und Weiterentwicklung des MIT-lizenzierten Audiospiels **Survive The Wild** aus **[samtupy/legacy_games](https://github.com/samtupy/legacy_games)** von **Sam Tupy** (inklusive der originalen, MIT-lizenzierten `.ogg`-Audiodateien; Originallizenz siehe [UPSTREAM_LICENSE.txt](UPSTREAM_LICENSE.txt)).
>
> *This project is a modernized, bilingual (German/English) cross-platform adaptation of **Survive The Wild**, originally created by **Sam Tupy** in [samtupy/legacy_games](https://github.com/samtupy/legacy_games) (MIT License, see [UPSTREAM_LICENSE.txt](UPSTREAM_LICENSE.txt)).*
>
> **Modernisierung, DE/EN-Lokalisierung, Wildnis-Modus, Windows/Linux/Android-Ports & Auto-Updater:** [Lauju1909](https://github.com/Lauju1909)

---

## ✨ Features
- **Klassik-Modus:** Originalgetreues 5-Minuten-Survival auf einem 50-Felder-Waldweg (Pflanzen sammeln, essen für +5 Gesundheit, Countdown-Warnungen bei 2 Min / 1 Min / 30 Sek / 10 Sek, Ziel: 150 Punkte).
- **Wildnis-Modus (Erweitert):** Behebt das ungenutzte Verwelken-System (`plant.act()`) des Originals und ergänzt **Goldkräuter** (+3 Punkte, +10 Gesundheit), **Dornenbüsche** (per Sprung überwindbar), **Kombo-Bonus** und 3 Schwierigkeitsgrade (Leicht / Normal / Schwer).
- **Echtes 2D-Stereo-Panning** mit allen 30 originalen MIT-`.ogg`-Sounds von Sam Tupy.
- **Zweisprachig (DE / EN):** Jederzeit umschaltbar (`L` auf Desktop, Sprach-Button auf Android).
- **Integrierter GitHub Auto-Updater:** Prüft automatisch auf neue Releases (`Windows .exe`, `Linux`, `Android .apk`) inklusive SHA-256-Prüfung.
- **Plattform-Trennung:**
  - **Windows & Linux (`desktop/`):** Native Python/Pygame-Anwendung mit `prism.dll` / `Tolk.dll` / `speech-dispatcher` (NVDA, JAWS, Orca) und visueller Zuschauer-Ansicht.
  - **Android (`android_app/`):** 100 % TalkBack-optimierte Capacitor-App mit `AriaQueue`, `StereoPannerNode`, großem Touchpad, Vibration und Offline-Service-Worker (`sw.js`).

## 🚀 Automatische Releases (Windows, Linux, Android)
Jeder Push auf `main` baut über GitHub Actions (`.github/workflows/build-release.yml`) automatisch:
- `Survive_The_Wild_Classic_vX.Y.Z_Windows.exe`
- `Survive_The_Wild_Classic_vX.Y.Z_Linux`
- `Survive_The_Wild_Classic_vX.Y.Z_Android.apk` (V1+V2+V3 signiert)
- `SHA256SUMS.txt`

## 📜 Lizenz / License
MIT License — siehe [LICENSE](LICENSE) und [UPSTREAM_LICENSE.txt](UPSTREAM_LICENSE.txt).
