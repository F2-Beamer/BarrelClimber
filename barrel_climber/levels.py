"""Level layouts.

Coordinate convention for every position tuple (x, y):
x is the left edge of the object, y is the top surface of the girder
the object stands on. Renderers subtract the object height themselves.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Girder:
    x1: int
    x2: int
    y: int


@dataclass(frozen=True)
class Ladder:
    x: int
    y_top: int
    y_bottom: int


@dataclass(frozen=True)
class Level:
    index: int
    name: str
    girders: tuple[Girder, ...]
    ladders: tuple[Ladder, ...]
    rivets: tuple[tuple[int, int], ...]
    hammers: tuple[tuple[int, int], ...]
    player_start: tuple[int, int]
    barrel_source: tuple[int, int]
    goal: tuple[int, int]
    spawn_interval: int


def _g(x1: int, x2: int, y: int) -> Girder:
    return Girder(x1, x2, y)


def _l(x: int, y_top: int, y_bottom: int) -> Ladder:
    return Ladder(x, y_top, y_bottom)


# Level 1: classic zig-zag of girders, barrels start top left.
_LEVEL_0 = Level(
    index=0,
    name="GIRDERS",
    girders=(
        _g(0, 224, 248), _g(0, 200, 216), _g(24, 224, 184),
        _g(0, 200, 152), _g(24, 224, 120), _g(0, 200, 88), _g(72, 152, 56),
    ),
    ladders=(
        _l(176, 216, 248), _l(64, 216, 248),
        _l(40, 184, 216), _l(120, 184, 216),
        _l(176, 152, 184), _l(88, 152, 184),
        _l(40, 120, 152), _l(136, 120, 152),
        _l(176, 88, 120),
        _l(104, 56, 88),
    ),
    rivets=(),
    hammers=((24, 152), (160, 216)),
    player_start=(8, 248),
    barrel_source=(16, 88),
    goal=(112, 56),
    spawn_interval=150,
)

# Level 2: mirrored zig-zag, barrels start top right.
_LEVEL_1 = Level(
    index=1,
    name="BRICKS",
    girders=(
        _g(0, 224, 248), _g(24, 224, 216), _g(0, 200, 184),
        _g(24, 224, 152), _g(0, 200, 120), _g(24, 224, 88), _g(72, 152, 56),
    ),
    ladders=(
        _l(120, 216, 248), _l(184, 216, 248),
        _l(48, 184, 216), _l(160, 184, 216),
        _l(96, 152, 184), _l(176, 152, 184),
        _l(40, 120, 152), _l(144, 120, 152),
        _l(64, 88, 120), _l(168, 88, 120),
        _l(128, 56, 88),
    ),
    rivets=(),
    hammers=((184, 184), (32, 120)),
    player_start=(8, 248),
    barrel_source=(200, 88),
    goal=(104, 56),
    spawn_interval=130,
)

# Level 3: seven tight floors.
_LEVEL_2 = Level(
    index=2,
    name="TOWER",
    girders=(
        _g(0, 224, 248), _g(0, 192, 220), _g(32, 224, 192), _g(0, 192, 164),
        _g(32, 224, 136), _g(0, 192, 108), _g(32, 224, 80), _g(72, 152, 52),
    ),
    ladders=(
        _l(112, 220, 248), _l(24, 220, 248),
        _l(40, 192, 220), _l(152, 192, 220),
        _l(104, 164, 192), _l(176, 164, 192),
        _l(48, 136, 164), _l(128, 136, 164),
        _l(88, 108, 136), _l(168, 108, 136),
        _l(56, 80, 108), _l(144, 80, 108),
        _l(96, 52, 80),
    ),
    rivets=(),
    hammers=((16, 164), (176, 108)),
    player_start=(200, 248),
    barrel_source=(208, 80),
    goal=(112, 52),
    spawn_interval=120,
)

# Level 4: collect every rivet to clear the stage.
_LEVEL_3 = Level(
    index=3,
    name="RIVETS",
    girders=(
        _g(0, 224, 248), _g(8, 216, 208), _g(16, 208, 168),
        _g(24, 200, 128), _g(32, 192, 88),
    ),
    ladders=(
        _l(32, 208, 248), _l(184, 208, 248),
        _l(40, 168, 208), _l(168, 168, 208),
        _l(104, 128, 168), _l(176, 128, 168),
        _l(48, 88, 128), _l(152, 88, 128),
    ),
    rivets=(
        (16, 208), (200, 208), (24, 168), (192, 168),
        (32, 128), (184, 128), (64, 88), (168, 88),
    ),
    hammers=((112, 208), (120, 128)),
    player_start=(100, 248),
    barrel_source=(40, 88),
    goal=(104, 88),
    spawn_interval=180,
)

LEVELS: tuple[Level, ...] = (_LEVEL_0, _LEVEL_1, _LEVEL_2, _LEVEL_3)


def get_level(loop_index: int, level_index: int) -> Level:
    """Return the level for a position in the endless loop (loop_index only affects speed)."""
    return LEVELS[level_index % len(LEVELS)]
