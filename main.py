"""Barrel Climber entry point."""

from __future__ import annotations

import sys

import pygame

from barrel_climber.audio import Audio
from barrel_climber.constants import FPS, SCREEN_H, SCREEN_W
from barrel_climber.controls import KEY_FULLSCREEN, KEY_JUMP, PAUSE_KEYS, read_input
from barrel_climber.display import Display
from barrel_climber.game import Game, State
from barrel_climber.render import draw_game
from barrel_climber.scoring import default_high_score_path
from barrel_climber.sprites import build_sprites


def _enable_dpi_awareness() -> None:
    """Stop Windows from blurring the window on scaled (high-DPI) displays."""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.user32.SetProcessDPIAware()
    except (AttributeError, OSError):
        pass


def update_audio(audio, game: Game, music_on: bool) -> bool:
    """Play this frame's sound events; music runs only while playing. Returns music state."""
    for name in game.events:
        audio.play(name)
    want_music = game.state == State.PLAYING
    if want_music and not music_on:
        audio.start_music()
    elif not want_music and music_on:
        audio.stop_music()
    return want_music


def main() -> None:
    _enable_dpi_awareness()
    pygame.init()
    display = Display()
    clock = pygame.time.Clock()
    canvas = pygame.Surface((SCREEN_W, SCREEN_H))
    sprites = build_sprites()
    audio = Audio()
    music_on = False
    game = Game.new(default_high_score_path())

    running = True
    while running:
        jump_pressed = pause_pressed = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == KEY_FULLSCREEN:
                    display.toggle_fullscreen()
                elif event.key in PAUSE_KEYS:
                    pause_pressed = True
                elif event.key == KEY_JUMP:
                    jump_pressed = True
        game.step(read_input(pygame.key.get_pressed(), jump_pressed, pause_pressed))
        music_on = update_audio(audio, game, music_on)
        draw_game(canvas, game, sprites)
        display.present(canvas)
        clock.tick(FPS)

    game.save_high_score()
    pygame.quit()


if __name__ == "__main__":
    main()
