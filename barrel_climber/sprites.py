"""Original pixel art, defined as text grids and turned into pygame surfaces.

All characters are original designs for Barrel Climber:
a climber in a yellow hard hat and teal jacket, a grey barrel-throwing
robot, and a finish flag.
"""

from __future__ import annotations

import pygame

Color = tuple[int, int, int]

PALETTE: dict[str, Color] = {
    "Y": (240, 200, 40),    # hard hat
    "S": (240, 180, 130),   # skin
    "K": (20, 20, 20),      # eyes / outlines
    "T": (30, 170, 160),    # jacket
    "D": (50, 60, 110),     # trousers
    "B": (100, 55, 20),     # boots, barrel bands
    "L": (200, 120, 50),    # barrel wood
    "G": (150, 160, 170),   # robot body
    "g": (80, 90, 100),     # robot shade
    "E": (230, 40, 40),     # robot eye / flag
    "W": (235, 235, 235),   # flag pole, hammer head
    "H": (130, 80, 40),     # hammer handle
    "R": (230, 60, 90),     # girder
    "r": (120, 20, 40),     # girder shade
    "C": (60, 200, 230),    # ladder
    "O": (250, 220, 60),    # rivet
}

GIRDER_TINTS: tuple[tuple[Color, Color], ...] = (
    ((230, 60, 90), (120, 20, 40)),     # GIRDERS
    ((210, 110, 60), (110, 50, 20)),    # BRICKS
    ((90, 150, 230), (30, 60, 120)),    # TOWER
    ((170, 90, 220), (70, 30, 110)),    # RIVETS
)

_HEAD = (
    "..YYYY..",
    ".YYYYYY.",
    "YYYYYYYY",
    "..SSSS..",
    "..SKSK..",
    "..SSSS..",
    "...SS...",
)
_BACK_HEAD = (
    "..YYYY..",
    ".YYYYYY.",
    "YYYYYYYY",
    "..SSSS..",
    "..SSSS..",
    "..SSSS..",
    "...SS...",
)

ART: dict[str, tuple[str, ...]] = {
    "player_stand": _HEAD + (
        ".TTTTTT.",
        "TTTTTTTT",
        "S.TTTT.S",
        "S.TTTT.S",
        "..DDDD..",
        "..DDDD..",
        "..D..D..",
        "..D..D..",
        ".BB..BB.",
    ),
    "player_walk_0": _HEAD + (
        ".TTTTTT.",
        "TTTTTTTT",
        "S.TTTT.S",
        "..TTTT.S",
        "..DDDD..",
        ".DD..DD.",
        ".D....D.",
        "D......D",
        "BB....BB",
    ),
    "player_walk_1": _HEAD + (
        ".TTTTTT.",
        "TTTTTTTT",
        "S.TTTT.S",
        "S.TTTT..",
        "..DDDD..",
        "...DD...",
        "...DD...",
        "...DD...",
        "..BBB...",
    ),
    "player_climb_0": (
        "S.YYYY..",
        "SYYYYYY.",
        "TYYYYYYY",
        "T.SSSS..",
        "T.SSSS..",
        "TTSSSS..",
        ".TTSSTT.",
        ".TTTTTTT",
        "..TTTT.T",
        "..TTTT.S",
        "..DDDD..",
        "..DDDD..",
        "..D..D..",
        "..D..BB.",
        "..D.....",
        ".BB.....",
    ),
    "player_climb_1": (
        "..YYYY.S",
        ".YYYYYYS",
        "YYYYYYYT",
        "..SSSS.T",
        "..SSSS.T",
        "..SSSSTT",
        ".TTSSTT.",
        "TTTTTTT.",
        "T.TTTT..",
        "S.TTTT..",
        "..DDDD..",
        "..DDDD..",
        "..D..D..",
        ".BB..D..",
        ".....D..",
        ".....BB.",
    ),
    "player_jump": _HEAD[:6] + (
        "S..SS..S",
        "STTTTTTS",
        ".TTTTTT.",
        "..TTTT..",
        "..TTTT..",
        "..DDDD..",
        ".DDDDDD.",
        ".D....D.",
        ".BB..BB.",
        "........",
    ),
    "barrel": (
        "..BBBB..",
        ".BLLLLB.",
        "BBBBBBBB",
        "BLLLLLLB",
        "BLLLLLLB",
        "BBBBBBBB",
        ".BLLLLB.",
        "..BBBB..",
    ),
    "hammer": (
        "WWWWWWW.",
        "WWWWWWW.",
        "WWWWWWW.",
        "...HH...",
        "...HH...",
        "...HH...",
        "...HH...",
        "...HH...",
    ),
    "rivet": (
        "........",
        "........",
        "........",
        "........",
        ".OOOOOO.",
        "OOOOOOOO",
        "OOOOOOOO",
        ".OOOOOO.",
    ),
    "ladder": (
        "C......C",
        "C......C",
        "CCCCCCCC",
        "C......C",
        "C......C",
        "C......C",
        "CCCCCCCC",
        "C......C",
    ),
    "girder": (
        "RRRRRRRR",
        "RrRRRRrR",
        "R.rRRr.R",
        "R..rr..R",
        "R..rr..R",
        "R.rRRr.R",
        "RrRRRRrR",
        "RRRRRRRR",
    ),
    "goal": (
        "WEEEEEE.",
        "WEEEEEEE",
        "WEEEEEE.",
        "WEEEEE..",
        "W.......",
        "W.......",
        "W.......",
        "W.......",
        "W.......",
        "W.......",
        "W.......",
        "W.......",
        "W.......",
        "W.......",
        "WW......",
        "WWW.....",
    ),
    "robot": (
        ".......E........",
        ".......g........",
        "....GGGGGGGG....",
        "...GGGGGGGGGG...",
        "...GgEEggEEgG...",
        "...GGGGGGGGGG...",
        "...GGgggggGGG...",
        "....GGGGGGGG....",
        "..gGGGGGGGGGGg..",
        ".ggGGgGGGGgGGgg.",
        ".gg.GGGGGGGG.gg.",
        ".gg.GGgGGgGG.gg.",
        "....GGGGGGGG....",
        "....gg....gg....",
        "....gg....gg....",
        "...ggg....ggg...",
    ),
}


def grid_to_surface(rows: tuple[str, ...], palette: dict[str, Color]) -> pygame.Surface:
    width = max(len(r) for r in rows)
    surf = pygame.Surface((width, len(rows)), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, key in enumerate(row):
            color = palette.get(key)
            if color is not None:
                surf.set_at((x, y), color)
    return surf


def build_sprites() -> dict[str, pygame.Surface]:
    sprites = {name: grid_to_surface(rows, PALETTE) for name, rows in ART.items()}
    sprites["player_dead"] = pygame.transform.flip(sprites["player_stand"], False, True)
    for index, (main, shade) in enumerate(GIRDER_TINTS):
        palette = dict(PALETTE, R=main, r=shade)
        sprites[f"girder_{index}"] = grid_to_surface(ART["girder"], palette)
    return sprites
