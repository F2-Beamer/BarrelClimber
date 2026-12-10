import json

import pytest

from barrel_climber.settings import VOLUME_MAX, Settings, load_settings, save_settings


def test_defaults():
    s = Settings()
    assert s.music_on and s.effects_on
    assert 0 <= s.music_volume <= VOLUME_MAX
    assert 0 <= s.effects_volume <= VOLUME_MAX


def test_levels_follow_switch_and_volume():
    s = Settings(music_on=True, music_volume=5, effects_on=False, effects_volume=10)
    assert s.music_level() == pytest.approx(0.5)
    assert s.effects_level() == 0.0


def test_change_volume_clamps():
    s = Settings(music_volume=VOLUME_MAX)
    s.change_volume("music", +1)
    assert s.music_volume == VOLUME_MAX
    s.effects_volume = 0
    s.change_volume("effects", -1)
    assert s.effects_volume == 0
    s.change_volume("effects", +1)
    assert s.effects_volume == 1


def test_roundtrip(tmp_path):
    p = tmp_path / "sub" / "settings.json"
    save_settings(p, Settings(music_on=False, music_volume=3, effects_on=True, effects_volume=9))
    assert load_settings(p) == Settings(music_on=False, music_volume=3, effects_on=True, effects_volume=9)


@pytest.mark.parametrize("content", ["", "{kaputt", "[" * 4000, json.dumps([1]), json.dumps("x")])
def test_broken_file_gives_defaults(tmp_path, content):
    p = tmp_path / "settings.json"
    p.write_text(content)
    assert load_settings(p) == Settings()


def test_missing_file_gives_defaults(tmp_path):
    assert load_settings(tmp_path / "none.json") == Settings()


def test_invalid_fields_fall_back_per_field(tmp_path):
    p = tmp_path / "settings.json"
    p.write_text(json.dumps({"music_on": "yes", "music_volume": 99, "effects_on": False, "effects_volume": True}))
    s = load_settings(p)
    d = Settings()
    assert s.music_on == d.music_on
    assert s.music_volume == VOLUME_MAX  # out of range is clamped
    assert s.effects_on is False
    assert s.effects_volume == d.effects_volume


def test_save_to_unwritable_path_does_not_raise(tmp_path):
    save_settings(tmp_path, Settings())
