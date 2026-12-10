"""Rolling barrels and their spawner. No pygame here."""

from __future__ import annotations

from .constants import BARREL_SIZE, BARREL_SPEED, GRAVITY, SCREEN_H, SCREEN_W
from .levels import Girder, Level

MIN_SPAWN_INTERVAL = 60
SPAWN_SHRINK_PER_LOOP = 0.9


class Barrel:
    def __init__(self, x: float, y: float, level: Level, direction: int = 1) -> None:
        self.x = float(x)
        self.y = float(y)
        self.direction = 1 if direction >= 0 else -1
        self.vy = 0.0
        self.alive = True
        self.scored = False  # set once the player has jumped over it
        self.on_girder: Girder | None = self._girder_below(level)

    def rect(self) -> tuple[int, int, int, int]:
        return (int(round(self.x)), int(round(self.y)), BARREL_SIZE, BARREL_SIZE)

    @property
    def bottom(self) -> float:
        return self.y + BARREL_SIZE

    def _center(self) -> float:
        return self.x + BARREL_SIZE / 2

    def _girder_below(self, level: Level) -> Girder | None:
        for g in level.girders:
            if abs(g.y - self.bottom) < 0.01 and g.x1 <= self._center() < g.x2:
                return g
        return None

    def step(self, level: Level, speed_mult: float) -> None:
        if not self.alive:
            return
        if self.on_girder is not None:
            self.x += self.direction * BARREL_SPEED * speed_mult
            g = self.on_girder
            if not g.x1 <= self._center() < g.x2:
                self.on_girder = None
                self.vy = 0.0
        else:
            prev_bottom = self.bottom
            self.y += self.vy
            self.vy += GRAVITY
            center = self._center()
            for g in level.girders:
                if prev_bottom < g.y <= self.bottom and g.x1 <= center < g.x2:
                    self.y = g.y - BARREL_SIZE
                    self.vy = 0.0
                    self.on_girder = g
                    self.direction = -self.direction
                    break
        if self.x < -BARREL_SIZE or self.x >= SCREEN_W or self.y > SCREEN_H:
            self.alive = False


class BarrelSpawner:
    def __init__(self, spawn_interval: int) -> None:
        self.spawn_interval = max(1, int(spawn_interval))
        self._counter = 0

    def interval_for(self, loop_index: int) -> int:
        shrunk = int(self.spawn_interval * SPAWN_SHRINK_PER_LOOP ** max(0, loop_index))
        return max(min(MIN_SPAWN_INTERVAL, self.spawn_interval), shrunk)

    def tick(self, level: Level, loop_index: int) -> Barrel | None:
        self._counter += 1
        if self._counter < self.interval_for(loop_index):
            return None
        self._counter = 0
        x, surface = level.barrel_source
        direction = 1 if x < SCREEN_W / 2 else -1
        return Barrel(x, surface - BARREL_SIZE, level, direction)
