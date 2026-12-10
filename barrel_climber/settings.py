"""Sound settings (music / effects on-off and volume), stored as JSON."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

from .storage import data_dir, read_json, write_json_atomic

VOLUME_MAX = 10


@dataclass
class Settings:
    music_on: bool = True
    music_volume: int = 6
    effects_on: bool = True
    effects_volume: int = 8

    def music_level(self) -> float:
        return self.music_volume / VOLUME_MAX if self.music_on else 0.0

    def effects_level(self) -> float:
        return self.effects_volume / VOLUME_MAX if self.effects_on else 0.0

    def change_volume(self, which: str, delta: int) -> None:
        attr = f"{which}_volume"
        setattr(self, attr, _clamp_volume(getattr(self, attr) + delta))


def _clamp_volume(v: int) -> int:
    return max(0, min(VOLUME_MAX, v))


def default_path() -> Path:
    return data_dir() / "settings.json"


def load_settings(path: Path) -> Settings:
    """Read settings; missing or invalid fields fall back to their defaults."""
    s = Settings()
    data = read_json(path)
    if not isinstance(data, dict):
        return s
    for key in ("music_on", "effects_on"):
        if isinstance(data.get(key), bool):
            setattr(s, key, data[key])
    for key in ("music_volume", "effects_volume"):
        value = data.get(key)
        if isinstance(value, int) and not isinstance(value, bool):
            setattr(s, key, _clamp_volume(value))
    return s


def save_settings(path: Path, settings: Settings) -> None:
    write_json_atomic(path, asdict(settings))
