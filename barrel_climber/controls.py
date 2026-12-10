"""Keyboard mapping: turns one frame of pygame events into game input."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

import pygame

from .game import InputState

KEY_LEFT = pygame.K_LEFT
KEY_RIGHT = pygame.K_RIGHT
KEY_UP = pygame.K_UP
KEY_DOWN = pygame.K_DOWN
KEY_JUMP = pygame.K_SPACE
KEY_PAUSE_A = pygame.K_ESCAPE
KEY_PAUSE_B = pygame.K_p
KEY_FULLSCREEN = pygame.K_F11
ENTER_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)
PAUSE_KEYS = (KEY_PAUSE_A, KEY_PAUSE_B)


@dataclass
class FrameEvents:
    quit: bool = False
    fullscreen: bool = False
    jump: bool = False
    pause: bool = False
    enter: bool = False
    back: bool = False
    up_pressed: bool = False
    down_pressed: bool = False
    left_pressed: bool = False
    right_pressed: bool = False
    backspace: bool = False
    text: str = ""


def collect_frame(events: Iterable[pygame.event.Event]) -> FrameEvents:
    f = FrameEvents()
    for event in events:
        if event.type == pygame.QUIT:
            f.quit = True
        elif event.type == pygame.KEYDOWN:
            k = event.key
            if k == KEY_FULLSCREEN:
                f.fullscreen = True
            if k in PAUSE_KEYS:
                f.pause = True
            if k == KEY_PAUSE_A:
                f.back = True
            if k == KEY_JUMP:
                f.jump = True
            if k in ENTER_KEYS:
                f.enter = True
            if k == KEY_UP:
                f.up_pressed = True
            if k == KEY_DOWN:
                f.down_pressed = True
            if k == KEY_LEFT:
                f.left_pressed = True
            if k == KEY_RIGHT:
                f.right_pressed = True
            if k == pygame.K_BACKSPACE:
                f.backspace = True
            ch = getattr(event, "unicode", "")
            if len(ch) == 1 and ch.isascii() and ch.isalnum():
                f.text += ch
    return f


def read_input(keys: Mapping[int, bool], frame: FrameEvents) -> InputState:
    """Held arrow keys plus this frame's edge-triggered presses."""
    return InputState(
        left=bool(keys[KEY_LEFT]),
        right=bool(keys[KEY_RIGHT]),
        up=bool(keys[KEY_UP]),
        down=bool(keys[KEY_DOWN]),
        jump=frame.jump,
        pause=frame.pause,
        enter=frame.enter,
        back=frame.back,
        up_pressed=frame.up_pressed,
        down_pressed=frame.down_pressed,
        left_pressed=frame.left_pressed,
        right_pressed=frame.right_pressed,
        backspace=frame.backspace,
        text=frame.text,
    )
