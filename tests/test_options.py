import pygame
import pytest

from barrel_climber import __version__
from barrel_climber.audio import Audio
from barrel_climber.constants import SCREEN_H, SCREEN_W
from barrel_climber.font import SUPPORTED_CHARS
from barrel_climber.game import MENU_ITEMS, OPTION_ITEMS, Game, InputState, State
from barrel_climber.render import VERSION_TEXT, draw_game
from barrel_climber.settings import VOLUME_MAX, Settings, load_settings, save_settings
from barrel_climber.sprites import build_sprites
from main import update_audio

ENTER = InputState(enter=True)
LEFT = InputState(left_pressed=True)
RIGHT = InputState(right_pressed=True)


def open_options(g):
    while MENU_ITEMS[g.menu_index] != "OPTIONS":
        g.step(InputState(down_pressed=True))
    g.step(ENTER)
    assert g.state == State.OPTIONS


def goto(g, item):
    while OPTION_ITEMS[g.option_index] != item:
        g.step(InputState(down_pressed=True))


def test_options_in_main_menu():
    assert "OPTIONS" in MENU_ITEMS
    assert MENU_ITEMS[-1] == "QUIT"


def test_settings_loaded_on_start(tmp_path):
    save_settings(tmp_path / "settings.json", Settings(music_on=False, music_volume=2))
    g = Game.new(tmp_path / "hs.json")
    assert g.settings.music_on is False
    assert g.settings.music_volume == 2


def test_toggle_music_with_enter_and_arrows(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    open_options(g)
    goto(g, "MUSIC")
    g.step(ENTER)
    assert g.settings.music_on is False
    g.step(RIGHT)
    assert g.settings.music_on is True


def test_effects_volume_changes_and_previews(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    open_options(g)
    goto(g, "EFFECTS VOLUME")
    before = g.settings.effects_volume
    g.step(LEFT)
    assert g.settings.effects_volume == before - 1
    assert "score" in g.events  # audible preview
    for _ in range(VOLUME_MAX + 3):
        g.step(RIGHT)
    assert g.settings.effects_volume == VOLUME_MAX


def test_music_volume_clamps_at_zero(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    open_options(g)
    goto(g, "MUSIC VOLUME")
    for _ in range(VOLUME_MAX + 3):
        g.step(LEFT)
    assert g.settings.music_volume == 0


def test_toggle_effects(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    open_options(g)
    goto(g, "EFFECTS")
    g.step(ENTER)
    assert g.settings.effects_on is False


def test_back_saves_settings(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    open_options(g)
    goto(g, "MUSIC VOLUME")
    g.step(LEFT)
    goto(g, "BACK")
    g.step(ENTER)
    assert g.state == State.MENU
    assert load_settings(tmp_path / "settings.json").music_volume == g.settings.music_volume


def test_escape_also_saves_and_leaves(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    open_options(g)
    goto(g, "MUSIC")
    g.step(ENTER)
    g.step(InputState(back=True))
    assert g.state == State.MENU
    assert load_settings(tmp_path / "settings.json").music_on is False


def test_option_navigation_wraps(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    open_options(g)
    g.step(InputState(up_pressed=True))
    assert OPTION_ITEMS[g.option_index] == "BACK"


class RecordingAudio:
    def __init__(self):
        self.played, self.music, self.levels = [], False, None

    def play(self, name):
        self.played.append(name)

    def start_music(self):
        self.music = True

    def stop_music(self):
        self.music = False

    def apply_levels(self, music, effects):
        self.levels = (music, effects)


def test_update_audio_applies_settings_and_plays_music_in_options(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    a = RecordingAudio()
    g.state = State.OPTIONS
    assert update_audio(a, g, False) is True
    assert a.levels == (g.settings.music_level(), g.settings.effects_level())
    g.settings.music_on = False
    assert update_audio(a, g, True) is False
    assert a.music is False


def test_audio_apply_levels_sets_sound_volumes():
    a = Audio()
    a.apply_levels(0.5, 0.0)
    assert a._music.get_volume() == pytest.approx(0.5, abs=0.01)
    assert all(s.get_volume() == 0 for s in a._sounds.values())
    a.apply_levels(7.0, -3.0)  # out-of-range values are clamped
    assert a._music.get_volume() == pytest.approx(1.0, abs=0.01)
    pygame.mixer.quit()


def test_disabled_audio_apply_levels_is_noop(monkeypatch):
    monkeypatch.setattr(pygame.mixer, "init", lambda *a, **k: (_ for _ in ()).throw(pygame.error("x")))
    Audio().apply_levels(0.5, 0.5)


def test_version_text_on_menu(tmp_path):
    assert VERSION_TEXT == f"V{__version__}"
    assert set(VERSION_TEXT) <= SUPPORTED_CHARS
    pygame.init()
    g = Game.new(tmp_path / "hs.json")
    surf = pygame.Surface((SCREEN_W, SCREEN_H))
    draw_game(surf, g, build_sprites())
    corner = {tuple(surf.get_at((x, y))[:3]) for x in range(SCREEN_W - 40, SCREEN_W) for y in range(SCREEN_H - 8, SCREEN_H)}
    assert corner != {(0, 0, 0)}


def test_options_screen_renders(tmp_path):
    pygame.init()
    g = Game.new(tmp_path / "hs.json")
    g.state = State.OPTIONS
    for item in OPTION_ITEMS:
        assert set(item) <= SUPPORTED_CHARS
    draw_game(pygame.Surface((SCREEN_W, SCREEN_H)), g, build_sprites())
