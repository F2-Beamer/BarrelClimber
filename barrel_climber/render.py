"""Draws the game state onto the 224x256 canvas."""

from __future__ import annotations

import pygame

from . import __version__
from .constants import BARREL_SIZE, PLAYER_H, PLAYER_W, SCREEN_H, SCREEN_W, TILE
from .font import draw_text, draw_text_big_centered, draw_text_centered, text_width
from .game import GAME_OVER_MIN_FRAMES, MENU_ITEMS, OPTION_ITEMS, Game, State
from .highscores import NAME_MAX
from .settings import VOLUME_MAX
from .hammer import HAMMER_HOVER

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (230, 60, 60)
CYAN = (60, 200, 230)
YELLOW = (250, 220, 60)
GREY = (150, 150, 150)
SELECTED = YELLOW
VERSION_TEXT = f"V{__version__}"

INSTRUCTIONS_LINES = (
    "GOAL",
    "CLIMB UP TO THE RED FLAG.",
    "ON LEVEL 4 COLLECT ALL YELLOW RIVETS.",
    "REACH THE GOAL BEFORE THE BONUS IS 0.",
    "",
    "DANGER",
    "THE ROBOT THROWS BARRELS - DODGE THEM",
    "OR JUMP OVER THEM.",
    "FALLING FROM A HIGH LEDGE COSTS A LIFE.",
    "",
    "HAMMER",
    "GRAB A HAMMER TO SMASH BARRELS FOR",
    "10 SECONDS. YOU CANNOT CLIMB WITH IT.",
    "",
    "CONTROLS",
    "LEFT / RIGHT    WALK",
    "UP / DOWN       CLIMB LADDERS",
    "SPACE           JUMP",
    "ESC OR P        PAUSE",
    "F11             FULLSCREEN",
    "",
    "POINTS",
    "JUMP OVER BARREL 100   SMASH BARREL 300",
    "RIVET 100   EXTRA LIFE AT 7000",
)
_HEADINGS = {"GOAL", "DANGER", "HAMMER", "CONTROLS", "POINTS"}

HAMMER_BLINK_FRAMES = 120


def draw_game(surface: pygame.Surface, game: Game, sprites: dict[str, pygame.Surface]) -> None:
    surface.fill(BLACK)
    screen = _SCREENS.get(game.state)
    if screen is not None:
        screen(surface, game, sprites)
        return
    _draw_level(surface, game, sprites)
    for b in game.barrels:
        if b.alive:
            img = sprites["barrel"]
            if (int(b.x) // 4) % 2:
                img = pygame.transform.rotate(img, 90)
            surface.blit(img, (int(b.x), int(b.y)))
    _draw_player(surface, game, sprites)
    _draw_hud(surface, game, sprites)
    _draw_overlay(surface, game)


def _draw_level(surface: pygame.Surface, game: Game, sprites: dict[str, pygame.Surface]) -> None:
    level = game.level
    for lad in level.ladders:
        for y in range(lad.y_top, lad.y_bottom, TILE):
            surface.blit(sprites["ladder"], (lad.x, y))
    girder = sprites.get(f"girder_{level.index}", sprites["girder"])
    for g in level.girders:
        for x in range(g.x1, g.x2, TILE):
            surface.blit(girder, (x, g.y), (0, 0, min(TILE, g.x2 - x), TILE))
    for rx, surface_y in game.rivets:
        surface.blit(sprites["rivet"], (rx, surface_y - TILE))
    for h in game.hammers:
        if not h.collected:
            hx, surface_y = h.pos
            surface.blit(sprites["hammer"], (hx, surface_y - HAMMER_HOVER))
    gx, gy = level.goal
    if not level.rivets:
        surface.blit(sprites["goal"], (gx, gy - 16))
    sx, sy = level.barrel_source
    surface.blit(sprites["robot"], (sx - 4, sy - 16))


def _player_sprite(game: Game, sprites: dict[str, pygame.Surface]) -> pygame.Surface:
    p = game.player
    if p.state == "dead":
        return sprites["player_dead"]
    if p.state == "jump" or p.state == "fall":
        return sprites["player_jump"]
    if p.state == "climb":
        return sprites[f"player_climb_{(int(p.y) // 4) % 2}"]
    if p.state == "walk":
        return sprites[f"player_walk_{(int(p.x) // 4) % 2}"]
    return sprites["player_stand"]


def _draw_player(surface: pygame.Surface, game: Game, sprites: dict[str, pygame.Surface]) -> None:
    p = game.player
    img = _player_sprite(game, sprites)
    if p.facing < 0 and p.state != "climb":
        img = pygame.transform.flip(img, True, False)
    x, y = int(round(p.x)), int(round(p.y))
    surface.blit(img, (x, y))
    hs = game.hammer
    if hs.is_active() and p.state != "dead":
        blinking = hs.active_frames < HAMMER_BLINK_FRAMES and (hs.active_frames // 8) % 2
        if not blinking:
            hammer = sprites["hammer"]
            if p.facing < 0:
                hammer = pygame.transform.flip(hammer, True, False)
            surface.blit(hammer, (x + PLAYER_W * p.facing, y + 2))


def _draw_hud(surface: pygame.Surface, game: Game, sprites: dict[str, pygame.Surface]) -> None:
    s = game.scoring
    draw_text(surface, "SCORE", 4, 2, RED)
    draw_text(surface, f"{s.score:06d}", 4, 9, WHITE)
    draw_text_centered(surface, "HIGH SCORE", 2, RED)
    draw_text_centered(surface, f"{s.high_score:06d}", 9, WHITE)
    bonus = f"BONUS {game.bonus_timer:04d}"
    draw_text(surface, bonus, SCREEN_W - text_width(bonus) - 4, 2, CYAN)
    number = game.loop_index * 4 + game.level_index + 1
    level_text = f"LEVEL {number}"
    draw_text(surface, level_text, SCREEN_W - text_width(level_text) - 4, 9, CYAN)
    icon = pygame.transform.scale(sprites["player_stand"], (PLAYER_W // 2, PLAYER_H // 2))
    for i in range(min(s.lives, 9)):
        surface.blit(icon, (4 + i * 6, 17))


def _draw_overlay(surface: pygame.Surface, game: Game) -> None:
    if game.state == State.PAUSED:
        _banner(surface, ["PAUSED", "ESC OR P TO CONTINUE"], YELLOW)
    elif game.state == State.LEVEL_CLEAR:
        _banner(surface, ["LEVEL CLEAR!", f"BONUS {game.bonus_timer}"], YELLOW)
    elif game.state == State.GAME_OVER:
        lines = ["GAME OVER"]
        if game.state_timer >= GAME_OVER_MIN_FRAMES:
            lines.append("PRESS ENTER")
        _banner(surface, lines, RED)


def _banner(surface: pygame.Surface, lines: list[str], color: tuple[int, int, int]) -> None:
    height = len(lines) * 8 + 8
    top = 112
    pygame.draw.rect(surface, BLACK, (24, top, SCREEN_W - 48, height))
    pygame.draw.rect(surface, color, (24, top, SCREEN_W - 48, height), 1)
    for i, line in enumerate(lines):
        draw_text_centered(surface, line, top + 5 + i * 8, color)


# --- menu screens -----------------------------------------------------------
def _footer(surface: pygame.Surface, text: str) -> None:
    draw_text_centered(surface, text, SCREEN_H_FOOTER, GREY)


SCREEN_H_FOOTER = 244


def _draw_menu(surface: pygame.Surface, game: Game, sprites: dict[str, pygame.Surface]) -> None:
    draw_text_big_centered(surface, "BARREL", 24, RED, 3)
    draw_text_big_centered(surface, "CLIMBER", 46, CYAN, 3)
    big_robot = pygame.transform.scale(sprites["robot"], (32, 32))
    surface.blit(big_robot, (40, 72))
    for i in range(3):
        surface.blit(sprites["barrel"], (80 + i * 12, 96))
    big_climber = pygame.transform.scale(sprites["player_stand"], (16, 32))
    surface.blit(big_climber, (168, 72))
    for x in range(32, SCREEN_W - 32, 8):
        surface.blit(sprites["girder"], (x, 104))
    draw_text_centered(surface, f"HIGH SCORE {game.scoring.high_score:06d}", 120, WHITE)
    for i, item in enumerate(MENU_ITEMS):
        y = 136 + i * 14
        if i == game.menu_index:
            draw_text_centered(surface, f"> {item} <", y, SELECTED)
        else:
            draw_text_centered(surface, item, y, WHITE)
    _footer(surface, "UP/DOWN: CHOOSE   ENTER: SELECT")
    draw_text(surface, VERSION_TEXT, SCREEN_W - text_width(VERSION_TEXT) - 3, SCREEN_H - 7, GREY)


def _draw_highscores(surface: pygame.Surface, game: Game, sprites: dict[str, pygame.Surface]) -> None:
    draw_text_big_centered(surface, "HIGH SCORES", 16, RED, 2)
    entries = game.table.entries
    if not entries:
        draw_text_centered(surface, "NO SCORES YET", 100, WHITE)
    for i, e in enumerate(entries):
        y = 48 + i * 16
        color = SELECTED if i == game.last_rank else WHITE
        draw_text(surface, f"{i + 1:2d}.", 48, y, color)
        draw_text(surface, e.name, 68, y, color)
        score = f"{e.score:06d}"
        draw_text(surface, score, SCREEN_W - 48 - text_width(score), y, color)
    _footer(surface, "ENTER: BACK")


def _draw_instructions(surface: pygame.Surface, game: Game, sprites: dict[str, pygame.Surface]) -> None:
    draw_text_big_centered(surface, "HOW TO PLAY", 6, RED, 2)
    for i, line in enumerate(INSTRUCTIONS_LINES):
        color = CYAN if line in _HEADINGS else WHITE
        draw_text(surface, line, 8, 26 + i * 8, color)
    _footer(surface, "ENTER: BACK")


def _draw_name_entry(surface: pygame.Surface, game: Game, sprites: dict[str, pygame.Surface]) -> None:
    draw_text_big_centered(surface, "NEW HIGH SCORE!", 50, YELLOW, 2)
    draw_text_big_centered(surface, f"{game.scoring.score:06d}", 76, WHITE, 2)
    draw_text_centered(surface, "ENTER YOUR NAME", 110, CYAN)
    shown = game.name_buffer + ("_" if len(game.name_buffer) < NAME_MAX else "")
    box_w = NAME_MAX * 4 * 2 + 16
    box = pygame.Rect((SCREEN_W - box_w) // 2, 124, box_w, 22)
    pygame.draw.rect(surface, CYAN, box, 1)
    draw_text_big_centered(surface, shown, 130, SELECTED, 2)
    _footer(surface, "TYPE A-Z 0-9   ENTER: OK")


def _draw_options(surface: pygame.Surface, game: Game, sprites: dict[str, pygame.Surface]) -> None:
    draw_text_big_centered(surface, "OPTIONS", 24, RED, 3)
    s = game.settings
    values = {
        "MUSIC": "ON" if s.music_on else "OFF",
        "EFFECTS": "ON" if s.effects_on else "OFF",
    }
    volumes = {"MUSIC VOLUME": (s.music_volume, s.music_on), "EFFECTS VOLUME": (s.effects_volume, s.effects_on)}
    for i, item in enumerate(OPTION_ITEMS):
        y = 76 + i * 24
        selected = i == game.option_index
        color = SELECTED if selected else WHITE
        label = f"> {item}" if selected else f"  {item}"
        if item == "BACK":
            draw_text_centered(surface, "> BACK <" if selected else "BACK", y + 8, color)
            continue
        draw_text(surface, label, 24, y, color)
        if item in values:
            draw_text(surface, values[item], 160, y, color)
        else:
            level, active = volumes[item]
            _volume_bar(surface, 120, y - 1, level, color if active else GREY)
    _footer(surface, "UP/DOWN: CHOOSE  LEFT/RIGHT: CHANGE")


def _volume_bar(surface: pygame.Surface, x: int, y: int, level: int, color: tuple[int, int, int]) -> None:
    for step in range(VOLUME_MAX):
        rect = pygame.Rect(x + step * 7, y, 5, 7)
        if step < level:
            surface.fill(color, rect)
        else:
            pygame.draw.rect(surface, GREY, rect, 1)
    draw_text(surface, f"{level:2d}", x + VOLUME_MAX * 7 + 2, y + 1, color)


_SCREENS = {
    State.MENU: _draw_menu,
    State.HIGHSCORES: _draw_highscores,
    State.INSTRUCTIONS: _draw_instructions,
    State.NAME_ENTRY: _draw_name_entry,
    State.OPTIONS: _draw_options,
}
