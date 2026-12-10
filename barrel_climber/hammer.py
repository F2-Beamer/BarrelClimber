"""Hammer pickup and the timed smashing power. No pygame here."""

from __future__ import annotations

from .barrel import Barrel
from .constants import HAMMER_DURATION_FRAMES, HAMMER_REACH, PLAYER_W
from .player import Player

HAMMER_SIZE = 8
HAMMER_HOVER = 12  # the pickup floats this many pixels above the girder surface

Rect = tuple[int, int, int, int]


def rects_overlap(a: Rect, b: Rect) -> bool:
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah


class Hammer:
    def __init__(self, pos: tuple[int, int]) -> None:
        self.pos = pos
        self.collected = False

    def rect(self) -> Rect:
        x, surface = self.pos
        return (x, surface - HAMMER_HOVER, HAMMER_SIZE, HAMMER_SIZE)

    def try_collect(self, player: Player) -> bool:
        if self.collected or not rects_overlap(self.rect(), player.rect()):
            return False
        self.collected = True
        return True


class HammerState:
    def __init__(self) -> None:
        self.active_frames = 0

    def activate(self) -> None:
        self.active_frames = HAMMER_DURATION_FRAMES

    def tick(self) -> None:
        if self.active_frames > 0:
            self.active_frames -= 1

    def is_active(self) -> bool:
        return self.active_frames > 0


def hammer_reach_rect(player: Player) -> Rect:
    x, y, w, h = player.rect()
    if player.facing >= 0:
        return (x, y, w + HAMMER_REACH, h)
    return (x - HAMMER_REACH, y, PLAYER_W + HAMMER_REACH, h)


def smash_check(hammer_state: HammerState, player: Player, barrels: list[Barrel]) -> list[Barrel]:
    if not hammer_state.is_active():
        return []
    reach = hammer_reach_rect(player)
    hit = [b for b in barrels if b.alive and rects_overlap(reach, b.rect())]
    for b in hit:
        b.alive = False
    return hit
