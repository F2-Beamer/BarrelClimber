"""Window handling: integer scaling of the 224x256 game surface and F11 fullscreen."""

from __future__ import annotations

import pygame

from .constants import SCALE, SCREEN_H, SCREEN_W, TITLE

WINDOW_SIZE = (SCREEN_W * SCALE, SCREEN_H * SCALE)


def fit_rect(window_size: tuple[int, int]) -> pygame.Rect:
    """Largest integer-scaled game rectangle centred in the window (letterboxed)."""
    win_w, win_h = window_size
    scale = max(1, min(win_w // SCREEN_W, win_h // SCREEN_H))
    rect = pygame.Rect(0, 0, SCREEN_W * scale, SCREEN_H * scale)
    rect.center = (win_w // 2, win_h // 2)
    return rect


class Display:
    def __init__(self, fullscreen: bool = False) -> None:
        pygame.display.set_caption(TITLE)
        self.fullscreen = False
        self._window = pygame.display.set_mode(WINDOW_SIZE)
        if fullscreen:
            self.toggle_fullscreen()

    def toggle_fullscreen(self) -> None:
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self._window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            # SDL keeps the fullscreen size on the first set_mode after leaving
            # fullscreen; re-creating the display subsystem gives a clean window.
            pygame.display.quit()
            pygame.display.init()
            pygame.display.set_caption(TITLE)
            self._window = pygame.display.set_mode(WINDOW_SIZE)

    def present(self, surface: pygame.Surface) -> None:
        target = fit_rect(self._window.get_size())
        self._window.fill((0, 0, 0))
        self._window.blit(pygame.transform.scale(surface, target.size), target.topleft)
        pygame.display.flip()
