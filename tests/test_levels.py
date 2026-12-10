from collections import deque

import pytest

from barrel_climber.constants import SCREEN_H, SCREEN_W, TILE
from barrel_climber.levels import LEVELS, get_level


def girder_under(level, x, y, width=TILE):
    for g in level.girders:
        if g.y == y and g.x1 <= x and x + width <= g.x2:
            return g
    return None


def test_four_levels_with_matching_index():
    assert len(LEVELS) == 4
    assert [lvl.index for lvl in LEVELS] == [0, 1, 2, 3]


@pytest.mark.parametrize("lvl", LEVELS)
def test_all_girders_inside_screen(lvl):
    for g in lvl.girders:
        assert 0 <= g.x1 < g.x2 <= SCREEN_W
        assert 0 < g.y < SCREEN_H


@pytest.mark.parametrize("lvl", LEVELS)
def test_every_ladder_connects_two_girders(lvl):
    for lad in lvl.ladders:
        assert lad.y_top < lad.y_bottom
        assert girder_under(lvl, lad.x, lad.y_bottom) is not None, lad
        assert girder_under(lvl, lad.x, lad.y_top) is not None, lad


@pytest.mark.parametrize("lvl", LEVELS)
def test_objects_rest_on_girders(lvl):
    points = [lvl.player_start, lvl.barrel_source, lvl.goal, *lvl.hammers, *lvl.rivets]
    for x, y in points:
        assert girder_under(lvl, x, y) is not None, (x, y)


@pytest.mark.parametrize("lvl", LEVELS)
def test_goal_and_rivets_reachable_from_start(lvl):
    start = girder_under(lvl, *lvl.player_start)
    seen = {start}
    todo = deque([start])
    while todo:
        g = todo.popleft()
        for lad in lvl.ladders:
            for a, b in ((lad.y_bottom, lad.y_top), (lad.y_top, lad.y_bottom)):
                if g.y == a and g.x1 <= lad.x and lad.x + TILE <= g.x2:
                    nxt = girder_under(lvl, lad.x, b)
                    if nxt not in seen:
                        seen.add(nxt)
                        todo.append(nxt)
    targets = [lvl.goal, *lvl.rivets, *lvl.hammers]
    for x, y in targets:
        assert girder_under(lvl, x, y) in seen, (x, y)


def test_rivet_level_has_rivets_and_others_do_not():
    assert LEVELS[3].rivets
    assert not any(lvl.rivets for lvl in LEVELS[:3])


def test_spawn_interval_positive():
    assert all(lvl.spawn_interval > 0 for lvl in LEVELS)


def test_get_level_loops():
    assert get_level(0, 0) is LEVELS[0]
    assert get_level(1, 0) is LEVELS[0]
    assert get_level(2, 3) is LEVELS[3]
    assert get_level(0, 5) is LEVELS[1]
