from barrel_climber.constants import START_LIVES
from barrel_climber.scoring import Scoring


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

