"""Score, lives and the persisted high score."""

from __future__ import annotations

import json
import os
from pathlib import Path

from .constants import EXTRA_LIFE_SCORE, START_LIVES

MAX_SCORE = 999_999_999
MAX_FILE_BYTES = 4096


def default_high_score_path() -> Path:
    return Path.home() / "BarrelClimber" / "highscore.json"


class Scoring:
    def __init__(self) -> None:
        self.high_score = 0
        self.reset_game()

    def reset_game(self) -> None:
        self.score = 0
        self.lives = START_LIVES
        self.extra_life_awarded = False

    def add_points(self, points: int) -> None:
        self.score = min(self.score + max(0, points), MAX_SCORE)
        if not self.extra_life_awarded and self.score >= EXTRA_LIFE_SCORE:
            self.extra_life_awarded = True
            self.lives += 1
        self.high_score = max(self.high_score, self.score)

    def lose_life(self) -> None:
        self.lives = max(0, self.lives - 1)


def load_high_score(path: Path) -> int:
    """Return the stored high score, or 0 if the file is missing or invalid."""
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            return 0
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        return 0
    if not isinstance(data, dict):
        return 0
    value = data.get("high_score")
    # bool is a subclass of int, reject it explicitly
    if isinstance(value, bool) or not isinstance(value, int):
        return 0
    if not 0 <= value <= MAX_SCORE:
        return 0
    return value


def save_high_score(path: Path, value: int) -> None:
    """Write the high score atomically; failures are ignored so the game keeps running."""
    tmp = path.with_name(path.name + ".tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text(json.dumps({"high_score": int(value)}), encoding="utf-8")
        os.replace(tmp, path)
    except OSError:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
