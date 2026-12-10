"""Top-10 high score table with names, stored as JSON in the user profile."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

MAX_ENTRIES = 10
NAME_MAX = 8
MAX_SCORE = 999_999_999
MAX_FILE_BYTES = 16 * 1024
ALLOWED_CHARS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
LEGACY_NAME = "???"


@dataclass(frozen=True)
class Entry:
    name: str
    score: int


def sanitize_name(raw: str) -> str:
    """Upper-case letters and digits only, at most NAME_MAX characters."""
    name = "".join(ch for ch in raw.upper() if ch in ALLOWED_CHARS)[:NAME_MAX]
    return name or "ANON"


class HighScoreTable:
    def __init__(self, entries: list[Entry] | None = None) -> None:
        self.entries: list[Entry] = []
        for e in entries or []:
            self._insert(e)

    @property
    def top_score(self) -> int:
        return self.entries[0].score if self.entries else 0

    def qualifies(self, score: int) -> bool:
        if score <= 0:
            return False
        return len(self.entries) < MAX_ENTRIES or score > self.entries[-1].score

    def add(self, name: str, score: int) -> int | None:
        """Insert a score; returns its 0-based rank, or None if it did not make the list."""
        if not self.qualifies(score):
            return None
        return self._insert(Entry(sanitize_name(name), min(int(score), MAX_SCORE)))

    def _insert(self, entry: Entry) -> int | None:
        rank = len(self.entries)
        for i, e in enumerate(self.entries):
            if entry.score > e.score:
                rank = i
                break
        self.entries.insert(rank, entry)
        del self.entries[MAX_ENTRIES:]
        return rank if rank < MAX_ENTRIES else None


def default_path() -> Path:
    return Path.home() / "BarrelClimber" / "highscore.json"


def _valid_score(value: object) -> bool:
    # bool is a subclass of int, reject it explicitly
    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= MAX_SCORE


def load_table(path: Path) -> HighScoreTable:
    """Read the table; a missing, oversized or broken file gives an empty table."""
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            return HighScoreTable()
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        return HighScoreTable()
    if not isinstance(data, dict):
        return HighScoreTable()
    if "entries" not in data and _valid_score(data.get("high_score")):
        legacy = data["high_score"]
        return HighScoreTable([Entry(LEGACY_NAME, legacy)] if legacy > 0 else [])
    raw = data.get("entries")
    if not isinstance(raw, list):
        return HighScoreTable()
    entries = []
    for item in raw[: MAX_ENTRIES * 2]:
        if isinstance(item, dict) and isinstance(item.get("name"), str) and _valid_score(item.get("score")):
            name = item["name"] if item["name"] == LEGACY_NAME else sanitize_name(item["name"])
            entries.append(Entry(name, item["score"]))
    return HighScoreTable(entries)


def save_table(path: Path, table: HighScoreTable) -> None:
    """Write atomically; failures are ignored so the game keeps running."""
    payload = {"entries": [{"name": e.name, "score": e.score} for e in table.entries]}
    tmp = path.with_name(path.name + ".tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text(json.dumps(payload), encoding="utf-8")
        os.replace(tmp, path)
    except OSError:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass


def record_score(path: Path, name: str, score: int) -> tuple[HighScoreTable, int | None]:
    """Re-read the file (another instance may have written), add the score, save."""
    table = load_table(path)
    rank = table.add(name, score)
    if rank is not None:
        save_table(path, table)
    return table, rank
