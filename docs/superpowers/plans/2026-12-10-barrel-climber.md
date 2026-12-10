# Barrel Climber Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ein lauffähiges Arcade-nahes Kletterspiel „Barrel Climber“ mit pygame, das per PyInstaller als einzelne .exe unter Windows 11 startet.

**Architecture:** Reine Spiellogik (Level, Spieler, Fässer, Punkte, Zustand) ohne pygame-Abhängigkeit, damit sie headless testbar ist. Darauf setzt eine dünne pygame-Schicht für Fenster, Eingabe, Zeichnen und Sound auf. Interne Auflösung 224×256, skaliert auf 3×.

**Tech Stack:** Python 3.11+, pygame 2.x, pytest, PyInstaller. Kein weiteres Framework.

**Spec:** `docs/superpowers/specs/2026-12-10-barrel-climber-design.md`

## Global Constraints

- Interne Auflösung: `SCREEN_W = 224`, `SCREEN_H = 256`, `SCALE = 3`, Fenster 672 × 768.
- Framerate: `FPS = 60`. Spiellogik zählt in Frames, nicht in Sekunden.
- Tiles: `TILE = 8` px. Spielerfigur 8 × 16 px, Fass 8 × 8 px.
- Extraleben einmalig bei `EXTRA_LIFE_SCORE = 7000`. Startleben `START_LIVES = 3`.
- Bonus-Timer: `BONUS_START = 5000`, sinkt um `BONUS_STEP = 100` alle `BONUS_INTERVAL = 60` Frames.
- Punkte: Fass übersprungen `100`, Fass mit Hammer `300`, Niete `100`.
- Texte im Spiel sind englisch: `HIGH SCORE`, `GAME OVER`, `BONUS`, `LEVEL`.
- Highscore-Pfad: `Path.home() / "BarrelClimber" / "highscore.json"`.
- Commit-Nachrichten enden mit `Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>`.
- Keine Nintendo-Figuren, Sprites oder Sounds. Alle Grafik- und Tondaten entstehen im Code.

## Review Focus

1. Highscore-Datei fehlt, ist leer oder defekt → Spiel startet mit Highscore 0, stürzt nicht ab. (Task 2)
2. Highscore-Datei nicht schreibbar → Spiel läuft weiter, Fehler wird verschluckt. (Task 2)
3. Sprung oder Klettern am Leiterende: Spieler bleibt nicht im Leeren hängen. (Task 4)
4. Fass rollt über den Levelrand hinaus → wird entfernt, bleibt nicht hängen. (Task 5)
5. Kein Audiogerät vorhanden → Spiel läuft stumm weiter. (Task 10)

## File Structure

```
Donkey_Kong/
  barrel_climber/
    __init__.py        – Paketmarker, Version
    constants.py       – alle Zahlen aus dem Global Constraints Block
    levels.py          – Level-Daten (Stahlträger, Leitern, Nieten, Startpositionen)
    player.py          – Bewegung, Springen, Klettern, Fallen (reine Logik)
    barrel.py          – Fässer: Spawn, Rollen, Fallen an Lücken, Entfernen
    hammer.py          – Hammer-Pickup und Hammer-Zustand
    scoring.py         – Punkte, Leben, Extraleben, Highscore-Persistenz
    game.py            – Zustandsmaschine: Spielen, Pause, Levelende, Game Over, Schleife
    display.py         – Fenster, Skalierung, F11-Vollbild (pygame)
    render.py          – Zeichnen aller Sprites und Texte (pygame)
    sprites.py         – prozedurale Pixelgrafik als Surface-Erzeugung (pygame)
    audio.py           – prozedurale Sound-Effekte und Chiptune (pygame.mixer)
    input.py           – Tastaturzuordnung als Konstanten
  main.py              – Einstiegspunkt, Hauptschleife
  tests/
    conftest.py        – setzt SDL_VIDEODRIVER/SDL_AUDIODRIVER auf dummy
    test_scoring.py
    test_levels.py
    test_player.py
    test_barrel.py
    test_hammer.py
    test_game.py
    test_render_smoke.py
    test_audio_smoke.py
  build/build_exe.ps1  – PyInstaller-Aufruf
  requirements.txt
  .gitignore
```

---

### Task 1: Projektgerüst und Git

**Files:**
- Create: `requirements.txt`, `.gitignore`, `barrel_climber/__init__.py`, `barrel_climber/constants.py`, `tests/conftest.py`

**Interfaces:**
- Consumes: nichts
- Produces: `barrel_climber.constants` mit allen Konstanten aus Global Constraints, exakt mit diesen Namen und Werten. Zusätzlich `JUMP_VY = -3.0`, `GRAVITY = 0.25`, `WALK_SPEED = 1.0`, `CLIMB_SPEED = 1.0`, `BARREL_SPEED = 1.0` (Basis, wird je Schleife mit `1.1 ** loop_index` skaliert).

- [ ] **Step 1: Git-Repo anlegen**

Run: `git init` im Projektordner
Expected: `Initialized empty Git repository`

- [ ] **Step 2: Konstanten und Paket anlegen**

`constants.py` enthält alle Werte aus Global Constraints und die Physikwerte aus Interfaces. Keine weiteren Werte.

- [ ] **Step 3: Test-Setup**

`tests/conftest.py` setzt `os.environ["SDL_VIDEODRIVER"] = "dummy"` und `os.environ["SDL_AUDIODRIVER"] = "dummy"`, bevor pygame importiert wird.

Run: `pip install pygame pytest pyinstaller` und `requirements.txt` mit den Versionen schreiben, die installiert wurden.

- [ ] **Step 4: Smoke-Test**

Test: `tests/test_constants.py` prüft `SCREEN_W == 224`, `SCREEN_H == 256`, `SCALE == 3`, `EXTRA_LIFE_SCORE == 7000`.

Run: `pytest tests/test_constants.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add .
git commit -m "chore: project skeleton and constants

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>"
```

---

### Task 2: Punkte, Leben und Highscore-Persistenz

**Files:**
- Create: `barrel_climber/scoring.py`, `tests/test_scoring.py`

**Interfaces:**
- Consumes: `constants.START_LIVES`, `constants.EXTRA_LIFE_SCORE`
- Produces:
  - `class Scoring` mit `score: int`, `lives: int`, `high_score: int`, `extra_life_awarded: bool`
  - `Scoring.add_points(points: int) -> None` – addiert Punkte, vergibt einmalig ein Leben bei `>= EXTRA_LIFE_SCORE`
  - `Scoring.lose_life() -> None`
  - `Scoring.reset_game() -> None` – setzt Score, Leben, Extraleben-Flag zurück, behält `high_score`
  - `load_high_score(path: Path) -> int` – gibt 0 bei fehlender, leerer oder defekter Datei zurück
  - `save_high_score(path: Path, value: int) -> None` – legt Ordner an, schluckt `OSError`

- [ ] **Step 1: Failing tests schreiben**

```python
def test_extra_life_awarded_once(tmp_path):
    s = Scoring()
    s.add_points(6900)
    assert s.lives == START_LIVES
    s.add_points(100)
    assert s.lives == START_LIVES + 1
    s.add_points(5000)
    assert s.lives == START_LIVES + 1

def test_load_missing_file_returns_zero(tmp_path):
    assert load_high_score(tmp_path / "nope.json") == 0

def test_load_corrupt_file_returns_zero(tmp_path):
    p = tmp_path / "hs.json"
    p.write_text("{kaputt")
    assert load_high_score(p) == 0

def test_save_unwritable_path_does_not_raise(tmp_path):
    # Pfad, der ein Verzeichnis ist, lässt Schreiben scheitern
    save_high_score(tmp_path, 1234)

def test_reset_keeps_high_score():
    s = Scoring(); s.high_score = 500; s.add_points(200); s.reset_game()
    assert s.score == 0 and s.high_score == 500
```

- [ ] **Step 2: Tests laufen lassen, Fehlschlag prüfen**

Run: `pytest tests/test_scoring.py -v`
Expected: FAIL, `ModuleNotFoundError` oder `ImportError`

- [ ] **Step 3: `scoring.py` implementieren**

`high_score` wird beim Punkte-Addieren mitgeführt (`max`). `save_high_score` schreibt JSON `{"high_score": value}`.

- [ ] **Step 4: Tests laufen lassen, Erfolg prüfen**

Run: `pytest tests/test_scoring.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add barrel_climber/scoring.py tests/test_scoring.py
git commit -m "feat: scoring, lives and high score persistence

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>"
```

---

### Task 3: Leveldaten

**Files:**
- Create: `barrel_climber/levels.py`, `tests/test_levels.py`

**Interfaces:**
- Consumes: `constants.SCREEN_W`, `constants.SCREEN_H`, `constants.TILE`
- Produces:
  - `@dataclass(frozen=True) class Girder: x1: int, x2: int, y: int` – horizontales Segment, `y` ist die Oberkante der Standfläche in Pixeln, `x1 < x2`
  - `@dataclass(frozen=True) class Ladder: x: int, y_top: int, y_bottom: int` – `y_top < y_bottom`, `x` ist die linke Kante
  - `@dataclass(frozen=True) class Level: index: int, girders: tuple[Girder, ...], ladders: tuple[Ladder, ...], rivets: tuple[tuple[int, int], ...], player_start: tuple[int, int], barrel_source: tuple[int, int], goal: tuple[int, int]`
  - `LEVELS: tuple[Level, ...]` – genau 4 Level, Index 0 bis 3
  - `get_level(loop_index: int, level_index: int) -> Level`

- [ ] **Step 1: Failing tests schreiben**

```python
def test_four_levels():
    assert len(LEVELS) == 4

def test_all_girders_inside_screen():
    for lvl in LEVELS:
        for g in lvl.girders:
            assert 0 <= g.x1 < g.x2 <= SCREEN_W
            assert 0 <= g.y < SCREEN_H

def test_every_ladder_touches_a_girder():
    for lvl in LEVELS:
        for lad in lvl.ladders:
            assert any(g.x1 <= lad.x <= g.x2 and lad.y_bottom == g.y for g in lvl.girders)

def test_get_level_loops():
    assert get_level(0, 0) is LEVELS[0]
    assert get_level(1, 0) is LEVELS[0]
```

- [ ] **Step 2: Tests laufen lassen, Fehlschlag prüfen**

Run: `pytest tests/test_levels.py -v`
Expected: FAIL

- [ ] **Step 3: `levels.py` implementieren**

Vier Level mit eigenen Stahlträgern (je 5 bis 6 Segmente, leicht geneigt wie im Original, also `y` versetzt um 2 bis 4 Pixel), Leitern als Verbindung zwischen benachbarten Trägern, Nieten auf dem obersten Träger, Startposition unten links, Ziel oben mit Affe-Platzhalter (eigener Block, kein Nintendo-Charakter). Werte selbst festlegen, aber alle Bedingungen aus den Tests erfüllen.

- [ ] **Step 4: Tests laufen lassen, Erfolg prüfen**

Run: `pytest tests/test_levels.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add barrel_climber/levels.py tests/test_levels.py
git commit -m "feat: four level layouts

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>"
```

---

### Task 4: Spielerbewegung

**Files:**
- Create: `barrel_climber/player.py`, `tests/test_player.py`

**Interfaces:**
- Consumes: `levels.Level`, `levels.Girder`, `levels.Ladder`, `constants.WALK_SPEED`, `constants.CLIMB_SPEED`, `constants.JUMP_VY`, `constants.GRAVITY`
- Produces:
  - `class Player` mit `x: float`, `y: float`, `vy: float`, `state: str` (`"stand" | "walk" | "climb" | "jump" | "fall" | "dead"`), `facing: int` (`-1` oder `1`)
  - `Player.spawn(level: Level) -> None`
  - `Player.update(level: Level, left: bool, right: bool, up: bool, down: bool, jump_pressed: bool) -> None`
  - `Player.on_girder(level) -> Girder | None`
  - `Player.rect() -> tuple[int, int, int, int]` (x, y, 8, 16)

- [ ] **Step 1: Failing tests schreiben**

```python
def test_walk_right_on_girder(level0):
    p = Player(); p.spawn(level0)
    x0 = p.x
    p.update(level0, left=False, right=True, up=False, down=False, jump_pressed=False)
    assert p.x == x0 + WALK_SPEED

def test_jump_reaches_apex_within_range(level0):
    p = Player(); p.spawn(level0)
    p.update(level0, False, False, False, False, jump_pressed=True)
    y0 = p.y
    for _ in range(20):
        p.update(level0, False, False, False, False, False)
    assert y0 - min_y_seen >= 15  # Apex nach Spezifikation

def test_climb_up_requires_ladder(level0):
    p = Player(); p.spawn(level0)
    # Spieler steht nicht an einer Leiter, Hochklettern darf nichts bewegen
    y0 = p.y
    p.update(level0, False, False, True, False, False)
    assert p.y == y0

def test_fall_off_girder_end_enters_fall(level0):
    # Spieler an Trägerrand laufen lassen, muss in state "fall" wechseln
    ...
```

Der Fall-Test wird im Implementierungsschritt konkret ausgeschrieben, sobald Task 3 Level-Koordinaten bekannt sind. Die Assertion lautet: nach dem Verlassen des Trägers ist `state == "fall"` und `vy > 0` nach dem zweiten Frame.

- [ ] **Step 2: Tests laufen lassen, Fehlschlag prüfen**

Run: `pytest tests/test_player.py -v`
Expected: FAIL

- [ ] **Step 3: `player.py` implementieren**

Springen nur aus `stand` oder `walk`. Klettern nur, wenn Spielerrechteck mit einer Leiter überlappt. Am Leiterende oben wird der Spieler auf den Träger gesetzt, `state = "stand"`. Fallen ohne Träger unter den Füßen mit `GRAVITY`.

- [ ] **Step 4: Tests laufen lassen, Erfolg prüfen**

Run: `pytest tests/test_player.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add barrel_climber/player.py tests/test_player.py
git commit -m "feat: player movement, jump, climb and fall

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>"
```

---

### Task 5: Fässer

**Files:**
- Create: `barrel_climber/barrel.py`, `tests/test_barrel.py`

**Interfaces:**
- Consumes: `levels.Level`, `levels.Girder`, `constants.BARREL_SPEED`
- Produces:
  - `class Barrel` mit `x: float`, `y: float`, `vx: float`, `vy: float`, `on_girder: Girder | None`, `alive: bool`
  - `Barrel.step(level: Level, speed_mult: float) -> None` – rollt auf dem Träger, fällt an Lücken, entfernt sich bei `x` außerhalb `[-8, SCREEN_W]`
  - `Barrel.rect() -> tuple[int, int, int, int]`
  - `class BarrelSpawner` mit `spawn_interval: int`, `tick(level, loop_index) -> Barrel | None`

- [ ] **Step 1: Failing tests schreiben**

```python
def test_barrel_rolls_along_girder(level0):
    b = Barrel(x=10, y=level0.girders[0].y - 8, level=level0)
    x0 = b.x
    b.step(level0, speed_mult=1.0)
    assert b.x != x0

def test_barrel_falls_at_girder_end(level0):
    # Fass am Trägerende, kein Träger darunter -> fällt
    ...

def test_barrel_removed_at_left_edge(level0):
    b = Barrel(x=-9, y=level0.girders[0].y - 8, level=level0)
    b.step(level0, 1.0)
    assert not b.alive

def test_spawner_respects_interval(level0):
    sp = BarrelSpawner(spawn_interval=120)
    spawned = [sp.tick(level0, 0) for _ in range(119)]
    assert all(s is None for s in spawned)
    assert sp.tick(level0, 0) is not None
```

- [ ] **Step 2: Tests laufen lassen, Fehlschlag prüfen**

Run: `pytest tests/test_barrel.py -v`
Expected: FAIL

- [ ] **Step 3: `barrel.py` implementieren**

Rollrichtung wechselt nicht. Fassgeschwindigkeit: `BARREL_SPEED * speed_mult`, wobei `speed_mult = 1.1 ** loop_index`. Spawn am Ausgangspunkt des Levels.

- [ ] **Step 4: Tests laufen lassen, Erfolg prüfen**

Run: `pytest tests/test_barrel.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add barrel_climber/barrel.py tests/test_barrel.py
git commit -m "feat: barrels rolling, falling and spawning

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>"
```

---

### Task 6: Hammer

**Files:**
- Create: `barrel_climber/hammer.py`, `tests/test_hammer.py`

**Interfaces:**
- Consumes: `player.Player`, `barrel.Barrel`
- Produces:
  - `HAMMER_DURATION_FRAMES = 600` (in `constants.py` ergänzen)
  - `class Hammer` mit `pos: tuple[int, int]`, `collected: bool`
  - `Hammer.try_collect(player: Player) -> bool` – setzt `collected = True`, wenn Rechteck überlappt
  - `class HammerState` mit `active_frames: int`, `activate() -> None`, `tick() -> None`, `is_active() -> bool`
  - `smash_check(hammer_state: HammerState, player: Player, barrels: list[Barrel]) -> list[Barrel]` – gibt getroffene Fässer zurück und setzt sie auf `alive = False`

- [ ] **Step 1: Failing tests schreiben**

```python
def test_hammer_expires_after_duration():
    h = HammerState(); h.activate()
    for _ in range(HAMMER_DURATION_FRAMES):
        h.tick()
    assert not h.is_active()

def test_smash_only_overlapping_barrels():
    ...
```

- [ ] **Step 2: Tests laufen lassen, Fehlschlag prüfen**

Run: `pytest tests/test_hammer.py -v`
Expected: FAIL

- [ ] **Step 3: `hammer.py` implementieren**

Überlappung über `rect()`-Vergleich, nicht über Mittelpunkt.

- [ ] **Step 4: Tests laufen lassen, Erfolg prüfen**

Run: `pytest tests/test_hammer.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add barrel_climber/hammer.py tests/test_hammer.py barrel_climber/constants.py
git commit -m "feat: hammer pickup and barrel smashing

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>"
```

---

### Task 7: Zustandsmaschine des Spiels

**Files:**
- Create: `barrel_climber/game.py`, `tests/test_game.py`

**Interfaces:**
- Consumes: alle vorherigen Module
- Produces:
  - `class State(Enum)`: `PLAYING, PAUSED, DYING, LEVEL_CLEAR, GAME_OVER`
  - `class Game` mit `state: State`, `level: Level`, `loop_index: int`, `level_index: int`, `player: Player`, `barrels: list[Barrel]`, `scoring: Scoring`, `bonus_timer: int`, `hammer: HammerState`
  - `Game.new(high_score_path: Path) -> Game`
  - `Game.step(input_state: InputState) -> None` – ein Frame
  - `Game.toggle_pause() -> None`

Regeln: Tod bei Kollision Spieler/Fass außerhalb Hammer → `DYING`, nach 90 Frames `PLAYING` mit neuem Leben oder `GAME_OVER`. Levelende bei Berührung des Ziels → `LEVEL_CLEAR`, Bonus wird addiert. Fass übersprungen: Spieler verlässt Fass oberhalb ohne Kollision, +100 einmalig pro Fass. Highscore beim Game Over speichern.

- [ ] **Step 1: Failing tests schreiben**

```python
def test_collision_costs_life(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    # Fass direkt auf Spieler setzen
    g.barrels.append(make_barrel_at(g.player.x, g.player.y, g.level))
    g.step(NO_INPUT)
    assert g.state == State.DYING
    assert g.scoring.lives == START_LIVES - 1

def test_game_over_saves_high_score(tmp_path):
    p = tmp_path / "hs.json"
    g = Game.new(p)
    g.scoring.add_points(1200)
    g.scoring.lives = 0
    g.state = State.DYING
    ... # Frames durchlaufen
    assert load_high_score(p) == 1200

def test_loop_increments_after_last_level(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    g.level_index = 3; g.state = State.LEVEL_CLEAR
    g.advance_level()
    assert g.level_index == 0 and g.loop_index == 1

def test_bonus_added_on_level_clear(tmp_path):
    ...
```

- [ ] **Step 2: Tests laufen lassen, Fehlschlag prüfen**

Run: `pytest tests/test_game.py -v`
Expected: FAIL

- [ ] **Step 3: `game.py` implementieren**

`InputState` als `@dataclass` mit den Feldern `left, right, up, down, jump, hammer_toggle_pause`. Pause über `Escape` und `P`. Bonus-Timer zählt nur in `PLAYING`.

- [ ] **Step 4: Tests laufen lassen, Erfolg prüfen**

Run: `pytest tests/test_game.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add barrel_climber/game.py tests/test_game.py
git commit -m "feat: game state machine with lives, levels and bonus timer

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>"
```

---

### Task 8: Fenster, Eingabe und Einstiegspunkt

**Files:**
- Create: `barrel_climber/display.py`, `barrel_climber/input.py`, `main.py`

**Interfaces:**
- Consumes: `game.Game`, `game.InputState`, `constants.SCALE`, `constants.FPS`
- Produces:
  - `class Display` mit `toggle_fullscreen() -> None`, `present(surface: pygame.Surface) -> None` (skaliert auf Fenstergröße mit `pygame.transform.scale`, Integer-Skalierung mit Letterboxing, wenn Vollbild nicht passt)
  - `input.py`: Konstanten `KEY_LEFT = pygame.K_LEFT`, `KEY_RIGHT`, `KEY_UP`, `KEY_DOWN`, `KEY_JUMP = pygame.K_SPACE`, `KEY_PAUSE_A = pygame.K_ESCAPE`, `KEY_PAUSE_B = pygame.K_p`, `KEY_FULLSCREEN = pygame.K_F11`, `KEY_HAMMER_NONE` entfällt. Funktion `read_input() -> InputState`
  - `main.py`: `def main() -> None`, Hauptschleife mit `clock.tick(FPS)`, Pausen-/Vollbildtasten, Beendigung bei Fensterschließen

- [ ] **Step 1: Kein Unit-Test für Fenster, stattdessen Smoke-Test**

`tests/test_display_smoke.py` setzt Dummy-Video, erstellt `Display`, ruft `present` mit einem 224×256-Surface auf und prüft die Fenstergröße gleich `(672, 768)`.

- [ ] **Step 2: Smoke-Test laufen lassen, Fehlschlag prüfen**

Run: `pytest tests/test_display_smoke.py -v`
Expected: FAIL

- [ ] **Step 3: Implementieren**

`main.py` startet ohne Konsolenausgabe. Vollbild: Fenster-Flags wechseln, Skalierung neu berechnen. Bei unbekannten Tasten keine Reaktion.

- [ ] **Step 4: Smoke-Test laufen lassen, Erfolg prüfen**

Run: `pytest tests/test_display_smoke.py -v`
Expected: PASS

- [ ] **Step 5: Manueller Start**

Run: `python main.py`
Expected: Fenster 672 × 768, Titel `Barrel Climber`, F11 wechselt in Vollbild, Escape pausiert.

- [ ] **Step 6: Commit**

```bash
git add barrel_climber/display.py barrel_climber/input.py main.py tests/test_display_smoke.py
git commit -m "feat: window scaling, fullscreen toggle and entry point

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>"
```

---

### Task 9: Grafik

**Files:**
- Create: `barrel_climber/sprites.py`, `barrel_climber/render.py`, `tests/test_render_smoke.py`

**Interfaces:**
- Consumes: `game.Game`, `levels.Level`
- Produces:
  - `sprites.py`: `build_sprites() -> dict[str, pygame.Surface]` mit den Schlüsseln `"player_stand"`, `"player_walk_0"`, `"player_walk_1"`, `"player_climb_0"`, `"player_climb_1"`, `"player_jump"`, `"player_dead"`, `"barrel"`, `"hammer"`, `"rivet"`, `"ladder"`, `"girder"`, `"goal"`. Alle Surfaces mit Farbtiefe 32 und Alpha, Größen 8×16 für Spieler, 8×8 für übrige.
  - `render.py`: `draw_game(surface: pygame.Surface, game: Game, sprites: dict[str, pygame.Surface], font: pygame.font.Font) -> None`. Zeichnet Level, Leitern, Träger, Nieten, Fässer, Spieler, HUD (`HIGH SCORE`, `SCORE`, `BONUS`, `LEVEL`, Leben als Symbole), Overlays für `PAUSED`, `LEVEL CLEAR`, `GAME OVER`.

- [ ] **Step 1: Smoke-Test schreiben**

```python
def test_draw_game_does_not_raise(tmp_path):
    pygame.init()
    surf = pygame.Surface((SCREEN_W, SCREEN_H))
    game = Game.new(tmp_path / "hs.json")
    sprites = build_sprites()
    font = pygame.font.Font(None, 12)
    draw_game(surf, game, sprites, font)
    assert surf.get_size() == (SCREEN_W, SCREEN_H)

def test_all_sprite_keys_present():
    s = build_sprites()
    for key in ["player_stand", "barrel", "hammer", "rivet", "ladder", "girder", "goal"]:
        assert key in s
```

- [ ] **Step 2: Tests laufen lassen, Fehlschlag prüfen**

Run: `pytest tests/test_render_smoke.py -v`
Expected: FAIL

- [ ] **Step 3: Implementieren**

Pixelgrafik zeilenweise aus Zeichenketten bauen, z. B. `"..RR.."` mit Farbtabelle. Jede Figur selbst entwerfen. Keine Bilddateien einbinden, keine Vorlagen aus dem Original übernehmen.

- [ ] **Step 4: Tests laufen lassen, Erfolg prüfen**

Run: `pytest tests/test_render_smoke.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add barrel_climber/sprites.py barrel_climber/render.py tests/test_render_smoke.py
git commit -m "feat: procedural pixel art and HUD rendering

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>"
```

---

### Task 10: Sound

**Files:**
- Create: `barrel_climber/audio.py`, `tests/test_audio_smoke.py`

**Interfaces:**
- Consumes: `pygame.mixer`
- Produces:
  - `class Audio` mit `enabled: bool`, `play(name: str) -> None` (`"jump" | "death" | "score" | "level_clear" | "hammer"`), `start_music() -> None`, `stop_music() -> None`
  - `Audio.__init__()` prüft Mixer-Initialisierung; scheitert sie, setzt `enabled = False` und alle Methoden sind No-Ops.
  - Sounds werden als `pygame.sndarray` aus Sinus- und Rechteckwellen erzeugt, 22050 Hz, mono, 16 Bit.

- [ ] **Step 1: Smoke-Test schreiben**

```python
def test_audio_init_with_dummy_driver():
    a = Audio()
    a.play("jump")
    a.start_music()
    a.stop_music()

def test_audio_disabled_when_mixer_fails(monkeypatch):
    monkeypatch.setattr(pygame.mixer, "init", lambda *a, **k: (_ for _ in ()).throw(pygame.error("no device")))
    a = Audio()
    assert a.enabled is False
    a.play("jump")  # darf nicht werfen
```

- [ ] **Step 2: Tests laufen lassen, Fehlschlag prüfen**

Run: `pytest tests/test_audio_smoke.py -v`
Expected: FAIL

- [ ] **Step 3: Implementieren**

Chiptune-Schleife als kurze Melodie (8 bis 16 Töne), wiederholt über `pygame.mixer.Sound` mit `loops=-1`. Effekte kurz, 50 bis 300 ms.

- [ ] **Step 4: Tests laufen lassen, Erfolg prüfen**

Run: `pytest tests/test_audio_smoke.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add barrel_climber/audio.py tests/test_audio_smoke.py
git commit -m "feat: procedural sound effects and chiptune loop

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>"
```

---

### Task 11: Verknüpfung und Build

**Files:**
- Modify: `main.py`, `barrel_climber/game.py` (Audio-Aufrufe einbinden)
- Create: `build/build_exe.ps1`

**Interfaces:**
- Consumes: alle Module
- Produces: `build/build_exe.ps1` erzeugt `dist/BarrelClimber.exe`

- [ ] **Step 1: Verknüpfung prüfen**

Audio-Aufrufe in `game.py` bei Sprung, Tod, Punkt, Levelende, Hammer. Die Aufrufe laufen über ein übergebenes `Audio`-Objekt, nicht über globalen Zustand.

- [ ] **Step 2: Spielablauf-Test**

`tests/test_integration.py`: startet `Game` mit Dummy-Treibern, simuliert 600 Frames mit Sprüngen, prüft, dass kein Fehler auftritt und `state` einen gültigen Wert hat.

Run: `pytest -v`
Expected: alle Tests PASS

- [ ] **Step 3: PyInstaller-Skript**

`build/build_exe.ps1`:
```powershell
pyinstaller --onefile --windowed --name BarrelClimber main.py
```

- [ ] **Step 4: Build ausführen**

Run: `powershell -File build/build_exe.ps1`
Expected: `dist\BarrelClimber.exe` existiert, Start per Doppelklick öffnet das Spiel.

- [ ] **Step 5: Commit**

```bash
git add main.py barrel_climber/game.py build/build_exe.ps1 tests/test_integration.py
git commit -m "feat: wire audio, integration test and PyInstaller build

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>"
```

---

## Hinweise zur Ausführung

- Icon und Installer sind bewusst nicht enthalten. Sie folgen später als eigene Pläne.
- Pause (Escape/P) ist eine eigene Entscheidung dieses Plans, weil sie in der Grill-Me-Sitzung nicht ausdrücklich besprochen wurde.
- Die Fassgeschwindigkeitssteigerung von 10 % je Schleife ist ebenfalls eine Festlegung des Plans.
