"""Safe JSON file helpers shared by high scores and settings."""

from __future__ import annotations

import json
import os
from pathlib import Path

MAX_FILE_BYTES = 16 * 1024


def data_dir() -> Path:
    return Path.home() / "BarrelClimber"


def read_json(path: Path, max_bytes: int = MAX_FILE_BYTES) -> object | None:
    """Parsed JSON, or None if the file is missing, too large or broken."""
    try:
        if path.stat().st_size > max_bytes:
            return None
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        return None


def write_json_atomic(path: Path, payload: object) -> None:
    """Write via a temp file and os.replace; failures are ignored so the game keeps running."""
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
