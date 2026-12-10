# Barrel Climber – Design-Spezifikation

**Datum:** 2026-12-10
**Status:** Abgestimmt (Grill-Me-Sitzung)

## Ziel
Ein eigenständiges, Arcade-nahes Kletterspiel im Stil des Donkey-Kong-Prinzips (1981), mit eigenem Namen und eigenen Grafiken/Sounds. Lauffähig unter Windows 11 als .exe.

## Festlegungen
- **Technik:** Python 3.11+, pygame 2.x
- **Titel:** Barrel Climber (Fenstertitel, Dateiname `BarrelClimber.exe`)
- **Auflösung:** Intern 224 × 256 px, ganzzahlig auf 3× skaliert (672 × 768). F11 schaltet Vollbild um.
- **Steuerung (Tastatur):** Pfeiltasten links/rechts laufen, hoch/runter klettern, Leertaste springen, Escape beendet das Spiel nicht, sondern öffnet Pause. F11 Vollbild.
- **Spielregeln:** 3 Leben. Extraleben einmalig bei 7000 Punkten pro Spiel. Game Over bei 0 Leben.
- **Punkte:** Fass übersprungen 100, Fass mit Hammer zerschlagen 300, Niete eingesammelt 100, Bonus bei Levelende = Restwert des Bonus-Timers.
- **Bonus-Timer:** Start 5000, sinkt um 100 je 60 Frames (ca. 1 s). Bei 0 verliert man ein Leben.
- **Level:** 4 verschiedene Level (Fässe/Stahlträger, Leitern, Nieten), danach Schleife auf Level 1 mit erhöhter Fassgeschwindigkeit (+10 % je Durchlauf).
- **Grafik:** Eigene Pixelgrafik, im Code gezeichnet (keine Fremdassets, keine Nintendo-Figuren).
- **Sound:** Eigene Effekte (Sprung, Tod, Punkt, Levelende) und eine einfache eigene Chiptune-Schleife, prozedural erzeugt.
- **Texte:** Englisch (HIGH SCORE, GAME OVER, BONUS, LEVEL).
- **Highscore:** Lokale Datei `%USERPROFILE%\BarrelClimber\highscore.json`. Fehlt oder ist sie defekt, startet die Highscore bei 0.
- **Auslieferung:** Build mit PyInstaller zu einer einzelnen .exe. Quellcode im Projektordner.

## Nicht im Umfang
- Icon (wird später ausgewählt)
- Installer (wird später ergänzt)
- Gamepad-Unterstützung
- Online-Funktionen
