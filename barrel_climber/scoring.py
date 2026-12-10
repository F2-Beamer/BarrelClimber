"""Score, lives and the persisted high score."""

from __future__ import annotations


from .constants import EXTRA_LIFE_SCORE, START_LIVES

MAX_SCORE = 999_999_999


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

