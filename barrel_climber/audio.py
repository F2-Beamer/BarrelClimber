"""Procedurally generated sound effects and an original chiptune loop.

Everything is synthesised from square waves at start-up; no audio files
and no numpy are needed. If no audio device is available the game runs
silently.
"""

from __future__ import annotations

from array import array

import pygame

SAMPLE_RATE = 22050
EFFECT_NAMES = ("jump", "death", "score", "level_clear", "hammer")

# Original melody (note name, beats). "R" is a rest. Pentatonic, 8 bars.
_MELODY = (
    ("C5", 1), ("E5", 1), ("G5", 1), ("A5", 1), ("G5", 2), ("E5", 2),
    ("D5", 1), ("E5", 1), ("G5", 1), ("E5", 1), ("D5", 2), ("C5", 2),
    ("A4", 1), ("C5", 1), ("D5", 1), ("E5", 1), ("G5", 2), ("A5", 2),
    ("G5", 1), ("E5", 1), ("D5", 1), ("E5", 1), ("C5", 2), ("R", 2),
)
_BEAT_SECONDS = 0.15

_NOTE_INDEX = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}


def note_freq(name: str) -> float:
    if name == "R":
        return 0.0
    semitones = _NOTE_INDEX[name[0]] + (int(name[1:]) - 4) * 12
    return 440.0 * 2 ** (semitones / 12)


def square_wave(freq: float, seconds: float, rate: int, volume: float = 0.25) -> array:
    count = int(rate * seconds)
    out = array("h", bytes(2 * count))
    if freq <= 0 or count == 0:
        return out
    amp = int(32767 * max(0.0, min(1.0, volume)))
    period = rate / freq
    for i in range(count):
        # short linear fade-out over the last 10 % avoids clicks
        fade = min(1.0, (count - i) / max(1, count // 10))
        out[i] = int(amp * fade) if (i % period) < period / 2 else -int(amp * fade)
    return out


def sweep(start: float, end: float, seconds: float, rate: int, steps: int = 12,
          volume: float = 0.25) -> array:
    out = array("h")
    for k in range(steps):
        f = start + (end - start) * k / max(1, steps - 1)
        out.extend(square_wave(f, seconds / steps, rate, volume))
    return out


def sequence(notes: tuple[tuple[str, float], ...], beat: float, rate: int,
             volume: float = 0.25) -> array:
    out = array("h")
    for name, beats in notes:
        out.extend(square_wave(note_freq(name), beat * beats, rate, volume))
    return out


def _effects(rate: int) -> dict[str, array]:
    return {
        "jump": sweep(300, 700, 0.12, rate),
        "death": sweep(600, 80, 0.6, rate, steps=24),
        "score": sequence((("E6", 1), ("A6", 1)), 0.05, rate),
        "level_clear": sequence((("C5", 1), ("E5", 1), ("G5", 1), ("C6", 3)), 0.1, rate),
        "hammer": sequence((("G4", 1), ("R", 1), ("G4", 1)), 0.04, rate),
    }


class Audio:
    def __init__(self) -> None:
        self.enabled = False
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._music: pygame.mixer.Sound | None = None
        self._effects_level = 1.0
        try:
            pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1)
            spec = pygame.mixer.get_init()
            if spec is None or spec[1] != -16:
                return
            rate, _, channels = spec
            for name, samples in _effects(rate).items():
                self._sounds[name] = self._make_sound(samples, channels)
            self._music = self._make_sound(sequence(_MELODY, _BEAT_SECONDS, rate, 0.12), channels)
            self.enabled = True
        except (pygame.error, OSError):
            self.enabled = False

    @staticmethod
    def _make_sound(samples: array, channels: int) -> pygame.mixer.Sound:
        if channels > 1:
            interleaved = array("h")
            for s in samples:
                interleaved.extend([s] * channels)
            samples = interleaved
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def apply_levels(self, music: float, effects: float) -> None:
        """Set music and effects volume, each 0.0 (silent) to 1.0 (full)."""
        if not self.enabled:
            return
        music = max(0.0, min(1.0, music))
        effects = max(0.0, min(1.0, effects))
        self._effects_level = effects
        if self._music is not None:
            self._music.set_volume(music)
        for sound in self._sounds.values():
            sound.set_volume(effects)

    def play(self, name: str) -> None:
        sound = self._sounds.get(name)
        if self.enabled and sound is not None and self._effects_level > 0:
            sound.play()

    def start_music(self) -> None:
        if self.enabled and self._music is not None:
            self._music.stop()
            self._music.play(loops=-1)

    def stop_music(self) -> None:
        if self.enabled and self._music is not None:
            self._music.stop()
