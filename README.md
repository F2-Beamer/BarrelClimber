# Barrel Climber

Ein Retro-Kletterspiel für Windows im Stil der Arcade-Automaten der frühen 80er Jahre.
Klettere über Stahlträger und Leitern nach oben, weiche den Fässern des Roboters aus,
schnapp dir den Hammer und sammle Punkte für die Highscore-Liste.

Alle Grafiken, Figuren, Sounds und die Musik sind eigene Entwürfe und werden direkt im Code erzeugt.

**Version 1.0.0** · [Download](https://github.com/F2-Beamer/BarrelClimber/releases/latest) · [Release-Note](docs/release-notes/v1.0.0.md)

| Hauptmenü | Level 1 – Girders | Level 3 – Tower |
|:---:|:---:|:---:|
| ![Hauptmenü](docs/screenshots/menu.png) | ![Level 1](docs/screenshots/level1.png) | ![Level 3](docs/screenshots/level3.png) |

| Level 4 – Rivets | Highscores | Optionen |
|:---:|:---:|:---:|
| ![Level 4](docs/screenshots/level4.png) | ![Highscores](docs/screenshots/highscores.png) | ![Optionen](docs/screenshots/options.png) |

## Download und Start

1. Unter [Releases](https://github.com/F2-Beamer/BarrelClimber/releases/latest) die Datei `BarrelClimber.exe` herunterladen.
2. Per Doppelklick starten. Python oder weitere Dateien sind nicht nötig.

Die Exe ist nicht signiert. Beim ersten Start kann Windows SmartScreen deshalb „Der Computer wurde durch Windows geschützt“ anzeigen.
Klicke dann auf **Weitere Informationen** und anschließend auf **Trotzdem ausführen**.

**Systemvoraussetzungen:** Windows 10 oder 11 (64-bit), Tastatur.

## Spielprinzip

- **Ziel:** In den Leveln 1 bis 3 die rote Flagge oben erreichen. In Level 4 alle gelben Nieten einsammeln.
- **Gefahren:** Der Roboter wirft Fässer, die im Zickzack nach unten rollen. Ausweichen oder darüberspringen! Wer von einem hohen Absatz fällt, verliert ein Leben.
- **Hammer:** Damit zerschlägst du 10 Sekunden lang Fässer. Solange du ihn hältst, kannst du nicht klettern.
- **Bonus-Timer:** Er startet bei 5000 und sinkt jede Sekunde um 100. Der Restwert wird beim Erreichen des Ziels gutgeschrieben. Bei 0 kostet er ein Leben.
- **Schwierigkeit:** Nach Level 4 geht es wieder bei Level 1 los, und die Fässer werden jedes Mal 10 % schneller.

### Punkte

| Aktion | Punkte |
|---|---:|
| Über ein Fass springen | 100 |
| Fass mit dem Hammer zerschlagen | 300 |
| Niete einsammeln | 100 |
| Level geschafft | Restwert des Bonus-Timers |
| Extraleben | einmalig bei 7000 Punkten |

Du startest mit 3 Leben.

## Steuerung

| Taste | Funktion |
|---|---|
| Pfeil links / rechts | Laufen (im Optionsmenü: Wert ändern) |
| Pfeil hoch / runter | Leiter klettern (in Menüs: Auswahl) |
| Leertaste | Springen |
| Enter | In Menüs auswählen und bestätigen |
| Escape oder P | Pause (in Menüs: zurück) |
| F11 | Vollbild ein/aus |

## Menüs

- **START GAME:** Neues Spiel beginnen.
- **HIGH SCORES:** Die 10 besten Ergebnisse. Wer nach dem Game Over in die Liste kommt, gibt seinen Namen ein (bis zu 8 Zeichen, A–Z und 0–9).
- **INSTRUCTIONS:** Kurzanleitung im Spiel.
- **OPTIONS:** Musik und Effekte getrennt ein- oder ausschalten, Lautstärke jeweils in den Stufen 0 bis 10.
- **QUIT:** Spiel beenden.

## Gespeicherte Daten

Das Spiel legt im Benutzerprofil den Ordner `%USERPROFILE%\BarrelClimber\` an:

| Datei | Inhalt |
|---|---|
| `highscore.json` | Highscore-Liste (Top 10) |
| `settings.json` | Einstellungen für Musik und Effekte |

Fehlt eine Datei oder ist sie beschädigt, startet das Spiel mit Standardwerten. Zum Zurücksetzen einfach den Ordner löschen.

## Aus dem Quellcode starten

Voraussetzung ist Python 3.11 oder neuer.

```powershell
git clone https://github.com/F2-Beamer/BarrelClimber.git
cd BarrelClimber
pip install -r requirements.txt
python main.py
```

### Tests

```powershell
python -m pytest
```

### Exe bauen

```powershell
powershell -ExecutionPolicy Bypass -File build\build_exe.ps1
```

Das Skript führt zuerst alle Tests aus und baut nur bei Erfolg `dist\BarrelClimber.exe` mit PyInstaller.

### Screenshots neu erzeugen

```powershell
python tools\screenshots.py
```

Die Bilder werden direkt aus dem Spielcode gerendert und unter `docs/screenshots/` gespeichert.

## Projektstruktur

```
barrel_climber/     Spiel: Logik (Level, Spieler, Fässer, Hammer, Zustände), Grafik, Sound, Menüs
tests/              pytest-Tests
build/build_exe.ps1 Build-Skript für die Exe
tools/              Hilfsskripte (Screenshots)
docs/               Spezifikation, Plan, Release-Notes, Screenshots
main.py             Einstiegspunkt
```
