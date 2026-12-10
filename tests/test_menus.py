from barrel_climber.constants import START_LIVES
from barrel_climber.game import (
    GAME_OVER_AUTO_FRAMES, GAME_OVER_MIN_FRAMES, MENU_ITEMS, DYING_FRAMES, Game, InputState, State,
)
from barrel_climber.highscores import HighScoreTable, NAME_MAX, load_table, save_table

ENTER = InputState(enter=True)
NONE = InputState()


def run(g, frames, inp=NONE):
    for _ in range(frames):
        g.step(inp)


def select(g, item):
    while MENU_ITEMS[g.menu_index] != item:
        g.step(InputState(down_pressed=True))
    g.step(ENTER)


def lose_game(g, points):
    g.scoring.add_points(points)
    g.scoring.lives = 1
    g._die()
    run(g, DYING_FRAMES)
    assert g.state == State.GAME_OVER


def test_new_game_opens_menu_with_table_high_score(tmp_path):
    p = tmp_path / "hs.json"
    save_table(p, HighScoreTable(None))
    t = HighScoreTable()
    t.add("ANN", 4200)
    save_table(p, t)
    g = Game.new(p)
    assert g.state == State.MENU
    assert g.scoring.high_score == 4200


def test_menu_navigation_wraps(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    assert g.menu_index == 0
    g.step(InputState(up_pressed=True))
    assert g.menu_index == len(MENU_ITEMS) - 1
    g.step(InputState(down_pressed=True))
    assert g.menu_index == 0


def test_space_does_not_select_in_menu(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    run(g, 10, InputState(jump=True))
    assert g.state == State.MENU


def test_start_game_from_menu(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    select(g, "START GAME")
    assert g.state == State.PLAYING
    assert g.scoring.lives == START_LIVES
    assert g.level_index == 0


def test_high_scores_and_instructions_screens_return_to_menu(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    select(g, "HIGH SCORES")
    assert g.state == State.HIGHSCORES
    g.step(InputState(back=True))
    assert g.state == State.MENU
    select(g, "INSTRUCTIONS")
    assert g.state == State.INSTRUCTIONS
    g.step(ENTER)
    assert g.state == State.MENU


def test_quit_from_menu(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    select(g, "QUIT")
    assert g.quit_requested is True


def test_space_after_game_over_never_starts_a_new_game(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    select(g, "START GAME")
    lose_game(g, 0)
    for _ in range(GAME_OVER_AUTO_FRAMES + 200):
        g.step(InputState(jump=True))
        assert g.state != State.PLAYING
    assert g.state == State.MENU


def test_game_over_needs_delay_before_enter(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    select(g, "START GAME")
    lose_game(g, 0)
    g.step(ENTER)
    assert g.state == State.GAME_OVER
    run(g, GAME_OVER_MIN_FRAMES)
    g.step(ENTER)
    assert g.state == State.MENU


def test_qualifying_score_asks_for_name_and_saves_it(tmp_path):
    p = tmp_path / "hs.json"
    g = Game.new(p)
    select(g, "START GAME")
    lose_game(g, 1500)
    run(g, GAME_OVER_MIN_FRAMES)
    g.step(ENTER)
    assert g.state == State.NAME_ENTRY
    g.step(InputState(text="t"))
    g.step(InputState(text="oX"))
    g.step(InputState(backspace=True))
    g.step(InputState(text="m!"))
    g.step(InputState(jump=True, back=True))  # neither space nor escape leaves the entry
    assert g.state == State.NAME_ENTRY
    assert g.name_buffer == "TOM"
    g.step(ENTER)
    assert g.state == State.HIGHSCORES
    assert g.last_rank == 0
    assert [(e.name, e.score) for e in load_table(p).entries] == [("TOM", 1500)]
    g.step(ENTER)
    assert g.state == State.MENU
    assert g.scoring.high_score == 1500


def test_name_entry_length_limit(tmp_path):
    g = Game.new(tmp_path / "hs.json")
    select(g, "START GAME")
    lose_game(g, 100)
    run(g, GAME_OVER_MIN_FRAMES)
    g.step(ENTER)
    g.step(InputState(text="ABCDEFGHIJKL"))
    assert len(g.name_buffer) == NAME_MAX


def test_empty_name_is_saved_as_anon(tmp_path):
    p = tmp_path / "hs.json"
    g = Game.new(p)
    select(g, "START GAME")
    lose_game(g, 100)
    run(g, GAME_OVER_MIN_FRAMES)
    g.step(ENTER)
    g.step(ENTER)
    assert load_table(p).entries[0].name == "ANON"
