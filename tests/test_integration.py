import pygame

from barrel_climber.audio import Audio
from barrel_climber.constants import SCREEN_H, SCREEN_W
from barrel_climber.game import Game, InputState, State
from barrel_climber.render import draw_game
from barrel_climber.sprites import build_sprites
from main import update_audio


class RecordingAudio:
    def __init__(self):
        self.played = []
        self.music = False

    def play(self, name):
        self.played.append(name)

    def start_music(self):
        self.music = True

    def stop_music(self):
        self.music = False

    def apply_levels(self, music, effects):
        pass


def test_long_session_runs_without_errors(tmp_path):
    pygame.init()
    sprites = build_sprites()
    canvas = pygame.Surface((SCREEN_W, SCREEN_H))
    game = Game.new(tmp_path / "hs.json")
    game.start_new_game()
    audio = Audio()
    music_on = False
    seen = set()
    for frame in range(600):
        inp = InputState(
            right=(frame // 90) % 2 == 0,
            left=(frame // 90) % 2 == 1,
            up=frame % 200 > 150,
            jump=frame % 37 == 0,
            pause=frame in (300, 310),
        )
        game.step(inp)
        music_on = update_audio(audio, game, music_on)
        draw_game(canvas, game, sprites)
        seen.add(game.state)
    assert State.PAUSED in seen
    assert game.state in set(State)
    pygame.mixer.quit()


def test_update_audio_plays_events_and_follows_state(tmp_path):
    game = Game.new(tmp_path / "hs.json")
    game.start_new_game()
    audio = RecordingAudio()
    game.events = ["jump", "score"]
    assert update_audio(audio, game, False) is True
    assert audio.played == ["jump", "score"] and audio.music is True
    game.state = State.PAUSED
    game.events = []
    assert update_audio(audio, game, True) is False
    assert audio.music is False
