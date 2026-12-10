import pytest

from barrel_climber.barrel import Barrel, BarrelSpawner
from barrel_climber.constants import BARREL_SIZE, SCREEN_W
from barrel_climber.levels import LEVELS


@pytest.fixture
def level0():
    return LEVELS[0]


def test_barrel_rolls_along_girder(level0):
    b = Barrel(100, 248 - BARREL_SIZE, level0, direction=-1)
    b.step(level0, speed_mult=1.0)
    assert b.x == 99
    assert b.on_girder is not None


def test_speed_multiplier_scales_movement(level0):
    b = Barrel(100, 248 - BARREL_SIZE, level0, direction=1)
    b.step(level0, speed_mult=2.0)
    assert b.x == 102


def test_barrel_falls_at_girder_end_and_reverses(level0):
    b = Barrel(195, 216 - BARREL_SIZE, level0, direction=1)  # girder 0..200 at y=216
    for _ in range(80):
        b.step(level0, 1.0)
        if b.on_girder is not None and b.on_girder.y == 248:
            break
    assert b.on_girder is not None and b.on_girder.y == 248
    assert b.direction == -1


def test_barrel_rolling_off_left_edge_is_removed(level0):
    b = Barrel(2, 248 - BARREL_SIZE, level0, direction=-1)
    for _ in range(60):
        b.step(level0, 1.0)
        if not b.alive:
            break
    assert not b.alive


def test_barrel_removed_at_right_edge(level0):
    b = Barrel(SCREEN_W, 248 - BARREL_SIZE, level0, direction=1)
    b.step(level0, 1.0)
    assert not b.alive


def test_dead_barrel_does_not_move(level0):
    b = Barrel(100, 248 - BARREL_SIZE, level0, direction=1)
    b.alive = False
    b.step(level0, 1.0)
    assert b.x == 100


def test_spawner_respects_interval(level0):
    sp = BarrelSpawner(spawn_interval=120)
    spawned = [sp.tick(level0, 0) for _ in range(119)]
    assert all(s is None for s in spawned)
    b = sp.tick(level0, 0)
    assert b is not None
    assert (b.x, b.y + BARREL_SIZE) == level0.barrel_source


def test_spawn_direction_points_away_from_source_side():
    left_src = BarrelSpawner(1).tick(LEVELS[0], 0)
    right_src = BarrelSpawner(1).tick(LEVELS[1], 0)
    assert left_src.direction == 1
    assert right_src.direction == -1


def test_spawner_interval_shrinks_per_loop_but_has_floor():
    sp = BarrelSpawner(spawn_interval=150)
    assert sp.interval_for(0) == 150
    assert sp.interval_for(1) < 150
    assert sp.interval_for(50) == 60
