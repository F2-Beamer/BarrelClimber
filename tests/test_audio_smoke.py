import pygame
import pytest

from barrel_climber.audio import EFFECT_NAMES, Audio, square_wave


@pytest.fixture(autouse=True)
def clean_mixer():
    yield
    pygame.mixer.quit()


def test_audio_works_with_dummy_driver():
    a = Audio()
    assert a.enabled is True
    for name in EFFECT_NAMES:
        a.play(name)
    a.start_music()
    a.stop_music()


def test_unknown_effect_is_ignored():
    Audio().play("does-not-exist")


def test_audio_disabled_when_mixer_fails(monkeypatch):
    def boom(*args, **kwargs):
        raise pygame.error("no audio device")

    monkeypatch.setattr(pygame.mixer, "init", boom)
    a = Audio()
    assert a.enabled is False
    a.play("jump")
    a.start_music()
    a.stop_music()


def test_square_wave_length_and_range():
    samples = square_wave(440.0, 0.1, 22050, volume=0.5)
    assert len(samples) == 2205
    assert max(samples) <= 32767 and min(samples) >= -32768
    assert max(samples) > 0 and min(samples) < 0


def test_zero_frequency_is_silence():
    assert set(square_wave(0.0, 0.01, 22050)) == {0}
