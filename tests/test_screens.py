import pygame
import pytest

from barrel_climber.constants import SCREEN_H, SCREEN_W
from barrel_climber.font import SUPPORTED_CHARS, text_width
from barrel_climber.game import MENU_ITEMS, Game, State
from barrel_climber.highscores import HighScoreTable
from barrel_climber.render import INSTRUCTIONS_LINES, SELECTED, draw_game
from barrel_climber.sprites import build_sprites


@pytest.fixture(scope="module")
def sprites():
    pygame.init()
    return build_sprites()


def render(game, sprites):
    surf = pygame.Surface((SCREEN_W, SCREEN_H))
    draw_game(surf, game, sprites)
    return surf


def colors_in_rows(surf, y0, y1):
    return {tuple(surf.get_at((x, y))[:3]) for x in range(SCREEN_W) for y in range(y0, y1)}


def test_instructions_fit_screen_and_font():
    assert len(INSTRUCTIONS_LINES) * 8 + 40 <= SCREEN_H
    for line in INSTRUCTIONS_LINES:
        assert text_width(line) <= SCREEN_W - 8, line
        assert set(line.upper()) <= SUPPORTED_CHARS, line


def test_menu_items_use_supported_chars():
    for item in MENU_ITEMS:
        assert set(item) <= SUPPORTED_CHARS


def test_menu_highlights_selected_item(tmp_path, sprites):
    g = Game.new(tmp_path / "hs.json")
    surf = render(g, sprites)
    assert SELECTED in colors_in_rows(surf, 0, SCREEN_H)


def test_menu_does_not_show_level(tmp_path, sprites):
    g = Game.new(tmp_path / "hs.json")
    surf = render(g, sprites)
    girder = g.level.girders[0]
    assert surf.get_at((girder.x1, girder.y))[:3] == (0, 0, 0)


def test_high_score_screen_highlights_new_entry(tmp_path, sprites):
    g = Game.new(tmp_path / "hs.json")
    g.table = HighScoreTable()
    for i in range(10):
        g.table.add(f"P{i}", 1000 - i)
    g.last_rank = 3
    g.state = State.HIGHSCORES
    surf = render(g, sprites)
    assert SELECTED in colors_in_rows(surf, 0, SCREEN_H)


def test_empty_high_score_screen(tmp_path, sprites):
    g = Game.new(tmp_path / "hs.json")
    g.state = State.HIGHSCORES
    render(g, sprites)


@pytest.mark.parametrize("name", ["", "TOM", "ABCDEFGH"])
def test_name_entry_screen(tmp_path, sprites, name):
    g = Game.new(tmp_path / "hs.json")
    g.state = State.NAME_ENTRY
    g.name_buffer = name
    g.scoring.score = 123456
    render(g, sprites)


def test_instructions_screen(tmp_path, sprites):
    g = Game.new(tmp_path / "hs.json")
    g.state = State.INSTRUCTIONS
    render(g, sprites)
