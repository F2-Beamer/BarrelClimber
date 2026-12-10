"""Draws the game state onto the 224x256 canvas."""

from __future__ import annotations

import pygame

from .constants import BARREL_SIZE, PLAYER_H, PLAYER_W, SCREEN_W, TILE
from .font import draw_text, draw_text_centered, text_width
from .game import Game, State
from .hammer import HAMMER_HOVER

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (230, 60, 60)
CYAN = (60, 200, 230)
YELLOW = (250, 220, 60)

HAMMER_BLINK_FRAMES = 120


def draw_game(surface: pygame.Surface, game: Game, sprites: dict[str, pygame.Surface]) -> None:
    surface.fill(BLACK)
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
        if game.state_timer <= 0:
            lines.append("PRESS SPACE")
        _banner(surface, lines, RED)


def _banner(surface: pygame.Surface, lines: list[str], color: tuple[int, int, int]) -> None:
    height = len(lines) * 8 + 8
    top = 112
    pygame.draw.rect(surface, BLACK, (24, top, SCREEN_W - 48, height))
    pygame.draw.rect(surface, color, (24, top, SCREEN_W - 48, height), 1)
    for i, line in enumerate(lines):
        draw_text_centered(surface, line, top + 5 + i * 8, color)
