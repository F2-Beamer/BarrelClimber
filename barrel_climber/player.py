"""Player movement: walking, jumping, climbing and falling. No pygame here."""

from __future__ import annotations

from .constants import (
    CLIMB_SPEED, GRAVITY, JUMP_VY, PLAYER_H, PLAYER_W, SCREEN_H, SCREEN_W, WALK_SPEED,
)
from .levels import Girder, Ladder, Level

LADDER_SNAP = 3      # how far off-centre the player may be to grab a ladder
MAX_SAFE_DROP = 20   # landing more than this many pixels lower is fatal


class Player:
    def __init__(self) -> None:
        self.x = 0.0
        self.y = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.state = "stand"
        self.facing = 1
        self.ladder: Ladder | None = None
        self.air_start_feet = 0.0

    # --- geometry -------------------------------------------------------
    @property
    def feet(self) -> float:
        return self.y + PLAYER_H

    def _set_feet(self, feet: float) -> None:
        self.y = feet - PLAYER_H

    def rect(self) -> tuple[int, int, int, int]:
        return (int(round(self.x)), int(round(self.y)), PLAYER_W, PLAYER_H)

    def on_girder(self, level: Level) -> Girder | None:
        center = self.x + PLAYER_W / 2
        for g in level.girders:
            if abs(g.y - self.feet) < 0.01 and g.x1 <= center < g.x2:
                return g
        return None

    # --- lifecycle ------------------------------------------------------
    def spawn(self, level: Level) -> None:
        x, feet = level.player_start
        self.x = float(x)
        self._set_feet(float(feet))
        self.vx = self.vy = 0.0
        self.state = "stand"
        self.facing = 1
        self.ladder = None

    def update(self, level: Level, left: bool, right: bool, up: bool, down: bool,
               jump_pressed: bool) -> None:
        if self.state == "dead":
            return
        if self.state in ("jump", "fall"):
            self._update_air(level)
        elif self.state == "climb":
            self._update_climb(up, down)
        else:
            self._update_ground(level, left, right, up, down, jump_pressed)

    # --- states ---------------------------------------------------------
    def _update_ground(self, level: Level, left: bool, right: bool, up: bool, down: bool,
                       jump_pressed: bool) -> None:
        direction = (1 if right else 0) - (1 if left else 0)
        if jump_pressed:
            self.state = "jump"
            self.vy = JUMP_VY
            self.vx = direction * WALK_SPEED
            self.air_start_feet = self.feet
            return
        if up or down:
            ladder = self._ladder_at(level, going_up=up)
            if ladder is not None:
                self.ladder = ladder
                self.x = float(ladder.x)
                self.state = "climb"
                self._update_climb(up, down)
                return
        if direction:
            self.facing = direction
            self.x = _clamp(self.x + direction * WALK_SPEED, 0, SCREEN_W - PLAYER_W)
            self.state = "walk"
        else:
            self.state = "stand"
        if self.on_girder(level) is None:
            self.state = "fall"
            self.vx = 0.0
            self.vy = 0.0
            self.air_start_feet = self.feet

    def _update_climb(self, up: bool, down: bool) -> None:
        lad = self.ladder
        if lad is None:  # defensive: should not happen
            self.state = "fall"
            return
        if up and not down:
            self.y -= CLIMB_SPEED
            if self.feet <= lad.y_top:
                self._finish_climb(lad.y_top)
        elif down and not up:
            self.y += CLIMB_SPEED
            if self.feet >= lad.y_bottom:
                self._finish_climb(lad.y_bottom)

    def _finish_climb(self, feet: int) -> None:
        self._set_feet(float(feet))
        self.state = "stand"
        self.ladder = None

    def _update_air(self, level: Level) -> None:
        prev_feet = self.feet
        self.x = _clamp(self.x + self.vx, 0, SCREEN_W - PLAYER_W)
        self.y += self.vy
        self.vy += GRAVITY
        if self.feet > prev_feet:  # only land while moving down
            center = self.x + PLAYER_W / 2
            for g in level.girders:
                if prev_feet <= g.y <= self.feet and g.x1 <= center < g.x2:
                    self._set_feet(float(g.y))
                    self.vx = self.vy = 0.0
                    drop = g.y - self.air_start_feet
                    self.state = "dead" if drop > MAX_SAFE_DROP else "stand"
                    return
        if self.y > SCREEN_H:
            self.state = "dead"

    def _ladder_at(self, level: Level, going_up: bool) -> Ladder | None:
        for lad in level.ladders:
            if abs(self.x - lad.x) > LADDER_SNAP:
                continue
            end = lad.y_bottom if going_up else lad.y_top
            if abs(self.feet - end) < 0.01:
                return lad
        return None


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))
