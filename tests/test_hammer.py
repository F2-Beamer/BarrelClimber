import pytest

from barrel_climber.barrel import Barrel
from barrel_climber.constants import BARREL_SIZE, HAMMER_DURATION_FRAMES, PLAYER_H
from barrel_climber.hammer import Hammer, HammerState, smash_check
from barrel_climber.levels import LEVELS
from barrel_climber.player import Player


@pytest.fixture
def level0():
    return LEVELS[0]


def player_at(level, x, feet):
    p = Player()
    p.spawn(level)
    p.x, p.y = float(x), float(feet - PLAYER_H)
    return p


def test_collect_when_overlapping(level0):
    h = Hammer((100, 248))
    assert h.try_collect(player_at(level0, 102, 248)) is True
    assert h.collected


def test_collect_only_once(level0):
    h = Hammer((100, 248))
    p = player_at(level0, 100, 248)
    assert h.try_collect(p) is True
    assert h.try_collect(p) is False


def test_no_collect_when_far(level0):
    h = Hammer((100, 248))
    assert h.try_collect(player_at(level0, 140, 248)) is False
    assert not h.collected


def test_hammer_expires_after_duration():
    h = HammerState()
    h.activate()
    for _ in range(HAMMER_DURATION_FRAMES - 1):
        h.tick()
    assert h.is_active()
    h.tick()
    assert not h.is_active()


def test_smash_only_barrels_in_reach(level0):
    hs = HammerState()
    hs.activate()
    p = player_at(level0, 100, 248)
    p.facing = 1
    near = Barrel(110, 248 - BARREL_SIZE, level0, 1)
    far = Barrel(160, 248 - BARREL_SIZE, level0, 1)
    hit = smash_check(hs, p, [near, far])
    assert hit == [near]
    assert near.alive is False
    assert far.alive is True


def test_inactive_hammer_smashes_nothing(level0):
    p = player_at(level0, 100, 248)
    b = Barrel(104, 248 - BARREL_SIZE, level0, 1)
    assert smash_check(HammerState(), p, [b]) == []
    assert b.alive


def test_dead_barrels_are_ignored(level0):
    hs = HammerState()
    hs.activate()
    p = player_at(level0, 100, 248)
    b = Barrel(104, 248 - BARREL_SIZE, level0, 1)
    b.alive = False
    assert smash_check(hs, p, [b]) == []
