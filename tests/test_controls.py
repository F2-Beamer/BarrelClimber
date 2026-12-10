from collections import defaultdict

import pygame

from barrel_climber.controls import KEY_JUMP, KEY_LEFT, KEY_UP, collect_frame, read_input


def key(k, unicode=""):
    return pygame.event.Event(pygame.KEYDOWN, key=k, unicode=unicode, mod=0)


def test_collect_frame_maps_events():
    f = collect_frame([
        key(pygame.K_SPACE, " "), key(pygame.K_RETURN, "\r"), key(pygame.K_ESCAPE, "\x1b"),
        key(pygame.K_UP), key(pygame.K_DOWN), key(pygame.K_BACKSPACE, "\b"),
        key(pygame.K_a, "a"), key(pygame.K_7, "7"), key(pygame.K_F11),
    ])
    assert f.jump and f.enter and f.back and f.pause
    assert f.up_pressed and f.down_pressed and f.backspace and f.fullscreen
    assert f.text == "a7"
    assert not f.quit


def test_p_pauses_but_is_also_typed():
    f = collect_frame([key(pygame.K_p, "p")])
    assert f.pause and not f.back
    assert f.text == "p"


def test_keypad_enter_and_window_close():
    f = collect_frame([key(pygame.K_KP_ENTER, "\r"), pygame.event.Event(pygame.QUIT)])
    assert f.enter and f.quit


def test_control_characters_are_not_typed():
    f = collect_frame([key(pygame.K_TAB, "\t"), key(pygame.K_SPACE, " ")])
    assert f.text == ""


def test_read_input_combines_held_keys_and_frame():
    keys = defaultdict(bool, {KEY_LEFT: True, KEY_UP: True, KEY_JUMP: True})
    f = collect_frame([])
    inp = read_input(keys, f)
    assert inp.left and inp.up
    assert not inp.jump  # a held Space alone does not jump
    f = collect_frame([key(pygame.K_SPACE, " ")])
    assert read_input(keys, f).jump


def test_left_right_edges():
    f = collect_frame([key(pygame.K_LEFT), key(pygame.K_RIGHT)])
    assert f.left_pressed and f.right_pressed
    inp = read_input(defaultdict(bool), f)
    assert inp.left_pressed and inp.right_pressed
