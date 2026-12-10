from collections import defaultdict

import pygame
import pytest

from barrel_climber.constants import SCALE, SCREEN_H, SCREEN_W
from barrel_climber.controls import KEY_JUMP, KEY_LEFT, KEY_UP, read_input
from barrel_climber.display import Display, choose_window_scale, fit_rect


@pytest.fixture
def display():
    pygame.init()
    d = Display()
    yield d
    pygame.quit()


def test_window_has_scaled_size(display):
    assert pygame.display.get_surface().get_size() == (SCREEN_W * display.scale, SCREEN_H * display.scale)


def test_window_scale_fits_small_screens():
    assert choose_window_scale((1920, 1080)) == SCALE
    assert choose_window_scale((3840, 2160)) == SCALE
    assert choose_window_scale((1366, 768)) == 2
    assert choose_window_scale((1280, 800)) == 2
    assert choose_window_scale((640, 480)) == 1


def test_present_accepts_game_surface(display):
    display.present(pygame.Surface((SCREEN_W, SCREEN_H)))


def test_fullscreen_toggle_returns_to_window(display):
    display.toggle_fullscreen()
    assert display.fullscreen is True
    display.toggle_fullscreen()
    assert display.fullscreen is False
    assert pygame.display.get_surface().get_size() == (SCREEN_W * display.scale, SCREEN_H * display.scale)


def test_fit_rect_uses_integer_scale_and_centers():
    assert fit_rect((672, 768)) == pygame.Rect(0, 0, 672, 768)
    r = fit_rect((1920, 1080))  # 1080 // 256 = 4
    assert r.size == (SCREEN_W * 4, SCREEN_H * 4)
    assert r.centerx == 960


def test_fit_rect_never_below_scale_one():
    assert fit_rect((100, 100)).size == (SCREEN_W, SCREEN_H)


def test_read_input_maps_keys():
    keys = defaultdict(bool, {KEY_LEFT: True, KEY_UP: True, KEY_JUMP: True})
    inp = read_input(keys, jump_pressed=True, pause_pressed=False)
    assert inp.left and inp.up and inp.jump
    assert not inp.right and not inp.down and not inp.pause


def test_held_jump_key_alone_does_not_jump():
    keys = defaultdict(bool, {KEY_JUMP: True})
    assert read_input(keys, jump_pressed=False, pause_pressed=False).jump is False
