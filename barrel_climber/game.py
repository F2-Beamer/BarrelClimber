"""Game state machine: one call to Game.step() advances one frame. No pygame here."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path

from .barrel import Barrel, BarrelSpawner
from .constants import (
    BONUS_INTERVAL, BONUS_START, BONUS_STEP, LOOP_SPEEDUP, PLAYER_H, POINTS_BARREL_JUMP,
    POINTS_BARREL_SMASH, POINTS_RIVET,
)
from .hammer import Hammer, HammerState, rects_overlap, smash_check
from .levels import LEVELS, Level, get_level
from .player import Player
from .scoring import Scoring, load_high_score, save_high_score

DYING_FRAMES = 90
LEVEL_CLEAR_FRAMES = 120
GAME_OVER_MIN_FRAMES = 60
JUMP_SCORE_HEIGHT = 24  # a barrel this far below the feet still counts as jumped over

Rect = tuple[int, int, int, int]


@dataclass
class InputState:
    left: bool = False
    right: bool = False
    up: bool = False
    down: bool = False
    jump: bool = False
    pause: bool = False  # true only on the frame the key was pressed


class State(Enum):
    PLAYING = auto()
    PAUSED = auto()
    DYING = auto()
    LEVEL_CLEAR = auto()
    GAME_OVER = auto()


def _shrink(rect: Rect, dx: int, dy: int) -> Rect:
    x, y, w, h = rect
    return (x + dx, y + dy, w - 2 * dx, h - dy)


def rivet_rect(pos: tuple[int, int]) -> Rect:
    x, surface = pos
    return (x, surface - 4, 8, 4)


def goal_rect(pos: tuple[int, int]) -> Rect:
    x, surface = pos
    return (x, surface - 16, 8, 16)


class Game:
    def __init__(self, high_score_path: Path) -> None:
        self.high_score_path = high_score_path
        self.scoring = Scoring()
        self.loop_index = 0
        self.level_index = 0
        self.player = Player()
        self.events: list[str] = []
        self.state = State.PLAYING
        self.state_timer = 0
        self.start_level()

    @classmethod
    def new(cls, high_score_path: Path) -> "Game":
        game = cls(high_score_path)
        game.scoring.high_score = load_high_score(high_score_path)
        return game

    # --- level handling -------------------------------------------------
    @property
    def speed_mult(self) -> float:
        return LOOP_SPEEDUP ** self.loop_index

    def start_level(self) -> None:
        self.level: Level = get_level(self.loop_index, self.level_index)
        self.rivets: list[tuple[int, int]] = list(self.level.rivets)
        self._respawn()

    def _respawn(self) -> None:
        """Restart the current level after a death; collected rivets stay collected."""
        self.player.spawn(self.level)
        self.barrels: list[Barrel] = []
        self.spawner = BarrelSpawner(self.level.spawn_interval)
        self.hammers = [Hammer(p) for p in self.level.hammers]
        self.hammer = HammerState()
        self.bonus_timer = BONUS_START
        self._bonus_frames = 0
        self.state = State.PLAYING
        self.state_timer = 0

    def advance_level(self) -> None:
        self.level_index += 1
        if self.level_index >= len(LEVELS):
            self.level_index = 0
            self.loop_index += 1
        self.start_level()

    def save_high_score(self) -> None:
        """Write the high score unless the file already holds a higher one."""
        stored = load_high_score(self.high_score_path)
        if self.scoring.high_score > stored:
            save_high_score(self.high_score_path, self.scoring.high_score)

    # --- frame update ---------------------------------------------------
    def toggle_pause(self) -> None:
        if self.state == State.PLAYING:
            self.state = State.PAUSED
        elif self.state == State.PAUSED:
            self.state = State.PLAYING

    def step(self, inp: InputState) -> None:
        self.events = []
        if inp.pause and self.state in (State.PLAYING, State.PAUSED):
            self.toggle_pause()
            return
        if self.state == State.PLAYING:
            self._step_playing(inp)
        elif self.state == State.DYING:
            self.state_timer -= 1
            if self.state_timer <= 0:
                if self.scoring.lives > 0:
                    self._respawn()
                else:
                    self._game_over()
        elif self.state == State.LEVEL_CLEAR:
            self.state_timer -= 1
            if self.state_timer <= 0:
                self.advance_level()
        elif self.state == State.GAME_OVER:
            if self.state_timer > 0:
                self.state_timer -= 1
            elif inp.jump:
                self.scoring.reset_game()
                self.loop_index = 0
                self.level_index = 0
                self.start_level()

    def _step_playing(self, inp: InputState) -> None:
        p = self.player
        was_grounded = p.state in ("stand", "walk")
        can_climb = not self.hammer.is_active()
        p.update(self.level, inp.left, inp.right, inp.up and can_climb, inp.down and can_climb, inp.jump)
        if was_grounded and p.state == "jump":
            self.events.append("jump")
        if p.state == "dead":
            self._die()
            return

        for h in self.hammers:
            if h.try_collect(p):
                self.hammer.activate()
                self.events.append("hammer")
        self.hammer.tick()

        new_barrel = self.spawner.tick(self.level, self.loop_index)
        if new_barrel is not None:
            self.barrels.append(new_barrel)
        for b in self.barrels:
            b.step(self.level, self.speed_mult)

        for _ in smash_check(self.hammer, p, self.barrels):
            self._score(POINTS_BARREL_SMASH)

        self._score_jumped_barrels()

        hitbox = _shrink(p.rect(), 2, 2)
        if any(b.alive and rects_overlap(hitbox, _shrink(b.rect(), 1, 1)) for b in self.barrels):
            self._die()
            return
        self.barrels = [b for b in self.barrels if b.alive]

        for r in list(self.rivets):
            if rects_overlap(p.rect(), rivet_rect(r)):
                self.rivets.remove(r)
                self._score(POINTS_RIVET)

        self._bonus_frames += 1
        if self._bonus_frames >= BONUS_INTERVAL:
            self._bonus_frames = 0
            self.bonus_timer = max(0, self.bonus_timer - BONUS_STEP)
            if self.bonus_timer == 0:
                self._die()
                return

        if self.level.rivets:
            cleared = not self.rivets
        else:
            cleared = rects_overlap(p.rect(), goal_rect(self.level.goal))
        if cleared:
            self._level_clear()

    def _score_jumped_barrels(self) -> None:
        p = self.player
        if p.state != "jump":
            return
        px, _, pw, _ = p.rect()
        feet = p.y + PLAYER_H
        for b in self.barrels:
            if b.scored or not b.alive:
                continue
            # only barrels rolling on the girder the jump started from count
            if b.on_girder is None or b.on_girder.y != p.air_start_feet:
                continue
            bx, by, bw, _ = b.rect()
            if px < bx + bw and bx < px + pw and 0 <= by - feet < JUMP_SCORE_HEIGHT:
                b.scored = True
                self._score(POINTS_BARREL_JUMP)

    def _score(self, points: int) -> None:
        self.scoring.add_points(points)
        self.events.append("score")

    def _die(self) -> None:
        self.scoring.lose_life()
        self.player.state = "dead"
        self.state = State.DYING
        self.state_timer = DYING_FRAMES
        self.events.append("death")

    def _level_clear(self) -> None:
        self.scoring.add_points(self.bonus_timer)
        self.state = State.LEVEL_CLEAR
        self.state_timer = LEVEL_CLEAR_FRAMES
        self.events.append("level_clear")

    def _game_over(self) -> None:
        self.state = State.GAME_OVER
        self.state_timer = GAME_OVER_MIN_FRAMES
        self.save_high_score()
