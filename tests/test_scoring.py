import json

from barrel_climber.constants import START_LIVES
from barrel_climber.scoring import Scoring, load_high_score, save_high_score


def test_extra_life_awarded_once():
    s = Scoring()
    s.add_points(6900)
    assert s.lives == START_LIVES
    s.add_points(100)
    assert s.lives == START_LIVES + 1
    s.add_points(5000)
    assert s.lives == START_LIVES + 1


def test_high_score_follows_score():
    s = Scoring()
    s.add_points(300)
    assert s.high_score == 300


def test_lose_life_never_negative():
    s = Scoring()
    for _ in range(START_LIVES + 2):
        s.lose_life()
    assert s.lives == 0


def test_reset_keeps_high_score():
    s = Scoring()
    s.high_score = 500
    s.add_points(200)
    s.reset_game()
    assert s.score == 0
    assert s.lives == START_LIVES
    assert s.extra_life_awarded is False
    assert s.high_score == 500


def test_load_missing_file_returns_zero(tmp_path):
    assert load_high_score(tmp_path / "nope.json") == 0


def test_load_empty_file_returns_zero(tmp_path):
    p = tmp_path / "hs.json"
    p.write_text("")
    assert load_high_score(p) == 0


def test_load_corrupt_file_returns_zero(tmp_path):
    p = tmp_path / "hs.json"
    p.write_text("{kaputt")
    assert load_high_score(p) == 0


def test_load_rejects_wrong_types(tmp_path):
    p = tmp_path / "hs.json"
    for content in (["list"], {"high_score": "999"}, {"high_score": -5}, {"high_score": True}, 42):
        p.write_text(json.dumps(content))
        assert load_high_score(p) == 0


def test_save_and_load_roundtrip(tmp_path):
    p = tmp_path / "sub" / "hs.json"
    save_high_score(p, 1234)
    assert load_high_score(p) == 1234


def test_save_unwritable_path_does_not_raise(tmp_path):
    # the target path is a directory, so writing must fail quietly
    save_high_score(tmp_path, 1234)


def test_load_deeply_nested_json_returns_zero(tmp_path):
    p = tmp_path / "hs.json"
    p.write_text("[" * 4000)
    assert load_high_score(p) == 0
