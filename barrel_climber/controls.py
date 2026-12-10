"""Keyboard mapping."""

from __future__ import annotations

from collections.abc import Mapping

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
PAUSE_KEYS = (KEY_PAUSE_A, KEY_PAUSE_B)


def read_input(keys: Mapping[int, bool], jump_pressed: bool, pause_pressed: bool) -> InputState:
    """Build the frame's input. Jump and pause are edge-triggered (pressed this frame)."""
    return InputState(
        left=bool(keys[KEY_LEFT]),
        right=bool(keys[KEY_RIGHT]),
        up=bool(keys[KEY_UP]),
        down=bool(keys[KEY_DOWN]),
        jump=jump_pressed,
        pause=pause_pressed,
    )
