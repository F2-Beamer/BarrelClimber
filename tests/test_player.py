import pytest

from barrel_climber.constants import PLAYER_H, SCREEN_W, WALK_SPEED
from barrel_climber.levels import LEVELS
from barrel_climber.player import Player

NONE = dict(left=False, right=False, up=False, down=False, jump_pressed=False)


def press(**keys):
    d = dict(NONE)
    d.update(keys)
    return d


@pytest.fixture
def level0():
    return LEVELS[0]


def placed(level, x, feet):
    p = Player()
    p.spawn(level)
    p.x = float(x)
    p.y = float(feet - PLAYER_H)
    return p


def test_spawn_stands_on_start(level0):
    p = Player()
    p.spawn(level0)
    assert (p.x, p.y + PLAYER_H) == level0.player_start
    assert p.state == "stand"


def test_walk_right_on_girder(level0):
    p = placed(level0, 100, 248)
    p.update(level0, **press(right=True))
    assert p.x == 100 + WALK_SPEED
    assert p.state == "walk"
    assert p.facing == 1


def test_walk_clamped_at_screen_edges(level0):
    p = placed(level0, 0, 248)
    p.update(level0, **press(left=True))
    assert p.x == 0
    p = placed(level0, SCREEN_W - 8, 248)
    p.update(level0, **press(right=True))
    assert p.x == SCREEN_W - 8


def test_jump_reaches_apex_and_lands(level0):
    p = placed(level0, 100, 248)
    y0 = p.y
    p.update(level0, **press(jump_pressed=True))
    assert p.state == "jump"
    min_y = p.y
    for _ in range(40):
        p.update(level0, **NONE)
        min_y = min(min_y, p.y)
    assert y0 - min_y >= 15
    assert p.state == "stand"
    assert p.y == y0


def test_jump_carries_horizontal_momentum(level0):
    p = placed(level0, 100, 248)
    p.update(level0, **press(right=True, jump_pressed=True))
    for _ in range(40):
        p.update(level0, **NONE)
    assert p.x > 110


def test_climb_up_requires_ladder(level0):
    p = placed(level0, 100, 248)
    y0 = p.y
    p.update(level0, **press(up=True))
    assert p.y == y0
    assert p.state == "stand"


def test_climb_full_ladder_ends_on_upper_girder(level0):
    p = placed(level0, 65, 248)  # ladder at x=64, 216..248
    for _ in range(40):
        p.update(level0, **press(up=True))
    assert p.state == "stand"
    assert p.y + PLAYER_H == 216
    assert p.x == 64


def test_climb_down_from_ladder_top(level0):
    p = placed(level0, 64, 216)
    p.update(level0, **press(down=True))
    assert p.state == "climb"
    for _ in range(40):
        p.update(level0, **press(down=True))
    assert p.state == "stand"
    assert p.y + PLAYER_H == 248


def test_cannot_jump_while_climbing(level0):
    p = placed(level0, 64, 248)
    p.update(level0, **press(up=True))
    p.update(level0, **press(jump_pressed=True))
    assert p.state == "climb"


def test_walk_off_girder_end_falls_and_dies(level0):
    p = placed(level0, 196, 216)  # girder 0..200 at y=216, nothing until y=248
    p.update(level0, **press(right=True))
    p.update(level0, **NONE)
    assert p.state == "fall"
    assert p.vy > 0
    for _ in range(60):
        p.update(level0, **NONE)
    assert p.state == "dead"


def test_dead_player_does_not_move(level0):
    p = placed(level0, 100, 248)
    p.state = "dead"
    p.update(level0, **press(right=True))
    assert p.x == 100


def test_rect_has_player_size(level0):
    p = placed(level0, 100, 248)
    assert p.rect() == (100, 232, 8, 16)
