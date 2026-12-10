"""Render README screenshots straight from the game code (no window needed).

Usage: python tools/screenshots.py
Writes PNG files to docs/screenshots/.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pygame  # noqa: E402

from barrel_climber.constants import PLAYER_H, SCREEN_H, SCREEN_W  # noqa: E402
from barrel_climber.game import Game, State  # noqa: E402
from barrel_climber.highscores import HighScoreTable  # noqa: E402
from barrel_climber.render import draw_game  # noqa: E402
from barrel_climber.sprites import build_sprites  # noqa: E402

OUT = ROOT / "docs" / "screenshots"
SCALE = 2


def roll_barrels(game: Game, frames: int) -> None:
    """Advance only the barrels so the scene fills up without the player dying."""
    for _ in range(frames):
        b = game.spawner.tick(game.level, game.loop_index)
        if b is not None:
            game.barrels.append(b)
        for b in game.barrels:
            b.step(game.level, game.speed_mult)
        game.barrels = [b for b in game.barrels if b.alive]
        game._bonus_frames += 1
        if game._bonus_frames >= 60:
            game._bonus_frames = 0
            game.bonus_timer -= 100


def place(game: Game, x: float, feet: float, state: str, facing: int = 1, lift: float = 0) -> None:
    p = game.player
    p.x, p.y, p.state, p.facing = float(x), float(feet - PLAYER_H - lift), state, facing


def save(game: Game, sprites: dict, name: str) -> None:
    canvas = pygame.Surface((SCREEN_W, SCREEN_H))
    draw_game(canvas, game, sprites)
    big = pygame.transform.scale(canvas, (SCREEN_W * SCALE, SCREEN_H * SCALE))
    pygame.image.save(big, str(OUT / name))
    print("wrote", OUT / name)


def main() -> None:
    pygame.init()
    OUT.mkdir(parents=True, exist_ok=True)
    sprites = build_sprites()
    tmp = Path(tempfile.mkdtemp())

    def fresh() -> Game:
        g = Game.new(tmp / "hs.json")
        g.scoring.high_score = 18300
        return g

    g = fresh()
    save(g, sprites, "menu.png")

    g = fresh()
    g.start_new_game()
    g.scoring.add_points(2400)
    roll_barrels(g, 700)
    place(g, 120, 216, "jump", lift=14)
    save(g, sprites, "level1.png")

    g = fresh()
    g.start_new_game()
    g.level_index = 2
    g.start_level()
    g.scoring.add_points(11800)
    roll_barrels(g, 600)
    place(g, 104, 164 + 14, "climb")
    save(g, sprites, "level3.png")

    g = fresh()
    g.start_new_game()
    g.level_index = 3
    g.start_level()
    g.scoring.add_points(16200)
    g.rivets = g.rivets[3:]
    g.hammers[0].collected = True
    g.hammer.activate()
    roll_barrels(g, 500)
    place(g, 96, 208, "walk", facing=-1)
    save(g, sprites, "level4.png")

    g = fresh()
    g.state = State.OPTIONS
    g.option_index = 1
    save(g, sprites, "options.png")

    g = fresh()
    g.table = HighScoreTable()
    for name, score in [("ACE", 18300), ("RUBY", 15100), ("MAX", 12750), ("LENA", 9600), ("BOB", 7200),
                        ("ZED", 5400), ("KIM", 3100), ("JO", 1900)]:
        g.table.add(name, score)
    g.last_rank = 1
    g.state = State.HIGHSCORES
    save(g, sprites, "highscores.png")

    g = fresh()
    g.state = State.INSTRUCTIONS
    save(g, sprites, "instructions.png")
    pygame.quit()


if __name__ == "__main__":
    main()
