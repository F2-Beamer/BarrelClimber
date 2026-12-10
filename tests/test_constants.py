from barrel_climber.constants import EXTRA_LIFE_SCORE, SCALE, SCREEN_H, SCREEN_W


def test_screen_and_rule_constants():
    assert SCREEN_W == 224
    assert SCREEN_H == 256
    assert SCALE == 3
    assert EXTRA_LIFE_SCORE == 7000
