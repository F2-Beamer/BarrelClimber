"""Barrel Climber entry point."""

from __future__ import annotations

import sys

import pygame

from barrel_climber.audio import Audio
from barrel_climber.constants import FPS, SCREEN_H, SCREEN_W
from barrel_climber.controls import collect_frame, read_input
from barrel_climber.display import Display
from barrel_climber.game import Game, State
from barrel_climber.render import draw_game
from barrel_climber.highscores import default_path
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
    """Apply volume settings, play this frame's sound events and start/stop the music.

    Music runs while playing and in the options screen (to hear the volume).
    Returns whether music should now be running.
    """
    audio.apply_levels(game.settings.music_level(), game.settings.effects_level())
    for name in game.events:
        audio.play(name)
    want_music = game.state in (State.PLAYING, State.OPTIONS) and game.settings.music_on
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
    game = Game.new(default_path())

    running = True
    while running:
        frame = collect_frame(pygame.event.get())
        if frame.fullscreen:
            display.toggle_fullscreen()
        game.step(read_input(pygame.key.get_pressed(), frame))
        music_on = update_audio(audio, game, music_on)
        draw_game(canvas, game, sprites)
        display.present(canvas)
        clock.tick(FPS)
        running = not (frame.quit or game.quit_requested)

    pygame.quit()


if __name__ == "__main__":
    main()
