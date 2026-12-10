import pygame
import pytest

from barrel_climber.barrel import Barrel, BarrelSpawner
from barrel_climber.constants import SCREEN_H, SCREEN_W
from barrel_climber.font import draw_text, text_width
from barrel_climber.game import Game, State
from barrel_climber.levels import LEVELS
from barrel_climber.render import draw_game
from barrel_climber.sprites import build_sprites

SIZES = {
    "player_stand": (8, 16), "player_walk_0": (8, 16), "player_walk_1": (8, 16),
    "player_climb_0": (8, 16), "player_climb_1": (8, 16), "player_jump": (8, 16),
    "player_dead": (8, 16), "barrel": (8, 8), "hammer": (8, 8), "rivet": (8, 8),
    "ladder": (8, 8), "girder": (8, 8), "goal": (8, 16), "robot": (16, 16),
}


@pytest.fixture(scope="module")
def sprites():
    pygame.init()
    return build_sprites()


def test_all_sprite_keys_present_with_sizes(sprites):
    for key, size in SIZES.items():
        assert key in sprites, key
        assert sprites[key].get_size() == size, key


def test_each_level_has_girder_variant(sprites):
    for lvl in LEVELS:
        assert f"girder_{lvl.index}" in sprites


@pytest.mark.parametrize("state", list(State))
def test_draw_game_in_every_state(tmp_path, sprites, state):
    surf = pygame.Surface((SCREEN_W, SCREEN_H))
    game = Game.new(tmp_path / "hs.json")
    game.barrels.append(Barrel(100, 240, game.level, 1))
    game.hammer.activate()
    game.state = state
    draw_game(surf, game, sprites)
    assert surf.get_size() == (SCREEN_W, SCREEN_H)


@pytest.mark.parametrize("index", range(4))
def test_draw_every_level(tmp_path, sprites, index):
    surf = pygame.Surface((SCREEN_W, SCREEN_H))
    game = Game.new(tmp_path / "hs.json")
    game.level_index = index
    game.start_level()
    game.player.facing = -1
    draw_game(surf, game, sprites)


def test_girders_are_visible(tmp_path, sprites):
    surf = pygame.Surface((SCREEN_W, SCREEN_H))
    game = Game.new(tmp_path / "hs.json")
    game.start_new_game()
    draw_game(surf, game, sprites)
    g = game.level.girders[0]
    assert surf.get_at((g.x1, g.y))[:3] != (0, 0, 0)


def test_text_width_and_unknown_chars(sprites):
    surf = pygame.Surface((SCREEN_W, SCREEN_H))
    assert text_width("ABC") == 11  # 3 glyphs of 3 px + 2 gaps
    draw_text(surf, "HIGH SCORE 0123456789 ~@#", 0, 0, (255, 255, 255))
    assert surf.get_at((0, 0))[:3] == (255, 255, 255)  # top-left pixel of 'H'
