import pytest

from barrel_climber.barrel import Barrel, BarrelSpawner
from barrel_climber.constants import (
    BARREL_SIZE, BONUS_INTERVAL, BONUS_START, BONUS_STEP, PLAYER_H, POINTS_BARREL_JUMP,
    POINTS_BARREL_SMASH, POINTS_RIVET, START_LIVES,
)
from barrel_climber.game import DYING_FRAMES, GAME_OVER_MIN_FRAMES, LEVEL_CLEAR_FRAMES, Game, InputState, State
from barrel_climber.levels import LEVELS
from barrel_climber.scoring import load_high_score, save_high_score

NO_INPUT = InputState()


def quiet_game(tmp_path, level_index=0):
    g = Game.new(tmp_path / "hs.json")
    if level_index:
        g.level_index = level_index
        g.start_level()
    g.spawner = BarrelSpawner(10**9)  # no automatic barrels
    return g


def run(g, frames, inp=NO_INPUT):
    for _ in range(frames):
        g.step(inp)


def test_new_game_loads_high_score(tmp_path):
    save_high_score(tmp_path / "hs.json", 777)
    g = Game.new(tmp_path / "hs.json")
    assert g.scoring.high_score == 777
    assert g.state == State.PLAYING
    assert g.scoring.lives == START_LIVES


def test_collision_costs_life(tmp_path):
    g = quiet_game(tmp_path)
    px, py, _, _ = g.player.rect()
    g.barrels.append(Barrel(px, py + PLAYER_H - BARREL_SIZE, g.level, 1))
    g.step(NO_INPUT)
    assert g.state == State.DYING
    assert g.scoring.lives == START_LIVES - 1
    assert "death" in g.events


def test_respawn_after_dying(tmp_path):
    g = quiet_game(tmp_path)
    g.player.x += 50
    g.barrels.append(Barrel(150, 240, g.level, 1))
    g._die()
    run(g, DYING_FRAMES)
    assert g.state == State.PLAYING
    assert (g.player.x, g.player.y + PLAYER_H) == g.level.player_start
    assert g.barrels == []


def test_game_over_saves_high_score(tmp_path):
    p = tmp_path / "hs.json"
    g = quiet_game(tmp_path)
    g.scoring.add_points(1200)
    g.scoring.lives = 1
    g._die()
    run(g, DYING_FRAMES)
    assert g.state == State.GAME_OVER
    assert load_high_score(p) == 1200


def test_game_over_restart_needs_delay_and_jump(tmp_path):
    g = quiet_game(tmp_path)
    g.scoring.add_points(500)
    g.scoring.lives = 1
    g._die()
    run(g, DYING_FRAMES)
    g.step(InputState(jump=True))
    assert g.state == State.GAME_OVER
    run(g, GAME_OVER_MIN_FRAMES)
    g.step(InputState(jump=True))
    assert g.state == State.PLAYING
    assert g.scoring.score == 0
    assert g.scoring.lives == START_LIVES
    assert g.scoring.high_score == 500


def place_player_on_goal(g):
    gx, gy = g.level.goal
    g.player.x, g.player.y = float(gx), float(gy - PLAYER_H)


def test_bonus_added_on_level_clear(tmp_path):
    g = quiet_game(tmp_path)
    place_player_on_goal(g)
    g.step(NO_INPUT)
    assert g.state == State.LEVEL_CLEAR
    assert g.scoring.score == BONUS_START
    assert "level_clear" in g.events


def test_level_clear_advances_to_next_level(tmp_path):
    g = quiet_game(tmp_path)
    place_player_on_goal(g)
    g.step(NO_INPUT)
    run(g, LEVEL_CLEAR_FRAMES)
    assert g.state == State.PLAYING
    assert g.level_index == 1
    assert g.level is LEVELS[1]


def test_loop_increments_after_last_level(tmp_path):
    g = quiet_game(tmp_path, level_index=3)
    g.advance_level()
    assert g.level_index == 0
    assert g.loop_index == 1
    assert g.speed_mult == pytest.approx(1.1)


def test_rivet_level_needs_all_rivets(tmp_path):
    g = quiet_game(tmp_path, level_index=3)
    place_player_on_goal(g)
    g.step(NO_INPUT)
    assert g.state == State.PLAYING  # goal alone does not clear the rivet level
    remaining = list(g.rivets)
    for i, (rx, surface) in enumerate(remaining):
        g.player.x, g.player.y = float(rx), float(surface - PLAYER_H)
        g.player.state = "stand"
        g.step(NO_INPUT)
        assert g.scoring.score >= POINTS_RIVET * (i + 1)
    assert g.state == State.LEVEL_CLEAR


def test_bonus_timer_counts_down_and_kills_at_zero(tmp_path):
    g = quiet_game(tmp_path)
    run(g, BONUS_INTERVAL)
    assert g.bonus_timer == BONUS_START - BONUS_STEP
    g.bonus_timer = BONUS_STEP
    run(g, BONUS_INTERVAL)
    assert g.state == State.DYING


def test_pause_freezes_game(tmp_path):
    g = quiet_game(tmp_path)
    g.barrels.append(Barrel(150, 240, g.level, 1))
    g.step(InputState(pause=True))
    assert g.state == State.PAUSED
    x0, bonus0 = g.barrels[0].x, g.bonus_timer
    run(g, BONUS_INTERVAL * 2)
    assert g.barrels[0].x == x0 and g.bonus_timer == bonus0
    g.step(InputState(pause=True))
    assert g.state == State.PLAYING


def test_jump_emits_event_and_scores_over_barrel(tmp_path):
    g = quiet_game(tmp_path)
    g.player.x = 100.0
    g.step(InputState(jump=True))
    assert "jump" in g.events
    # a barrel passing right under the airborne player
    run(g, 6)
    feet = g.player.y + PLAYER_H
    g.barrels.append(Barrel(g.player.x, 248 - BARREL_SIZE, g.level, -1))
    assert g.barrels[0].y >= feet
    g.step(NO_INPUT)
    assert g.scoring.score == POINTS_BARREL_JUMP
    run(g, 3)
    assert g.scoring.score == POINTS_BARREL_JUMP  # only once per barrel


def test_hammer_pickup_and_smash(tmp_path):
    g = quiet_game(tmp_path)
    hx, surface = g.level.hammers[1]
    g.player.x, g.player.y = float(hx), float(surface - PLAYER_H)
    g.player.facing = 1
    g.step(NO_INPUT)
    assert g.hammer.is_active()
    assert "hammer" in g.events
    g.barrels.append(Barrel(hx + 10, surface - BARREL_SIZE, g.level, -1))
    g.step(NO_INPUT)
    assert g.scoring.score == POINTS_BARREL_SMASH
    assert g.state == State.PLAYING


def test_hammer_blocks_climbing(tmp_path):
    g = quiet_game(tmp_path)
    g.hammer.activate()
    g.player.x = 64.0  # ladder 64, 216..248
    g.step(InputState(up=True))
    assert g.player.state != "climb"


def test_falling_to_death_costs_life(tmp_path):
    g = quiet_game(tmp_path)
    g.player.x, g.player.y = 196.0, float(216 - PLAYER_H)
    for _ in range(80):
        g.step(InputState(right=True))
        if g.state != State.PLAYING:
            break
    assert g.state == State.DYING


def test_barrel_on_lower_girder_does_not_score(tmp_path):
    g = quiet_game(tmp_path, level_index=2)  # TOWER: girders 220 and 248 only 28 px apart
    g.player.x, g.player.y = 100.0, float(220 - PLAYER_H)
    g.step(InputState(jump=True))
    g.barrels.append(Barrel(100, 248 - BARREL_SIZE, g.level, -1))
    run(g, 3)
    assert g.scoring.score == 0


def test_save_never_lowers_stored_high_score(tmp_path):
    p = tmp_path / "hs.json"
    g = Game.new(p)  # file missing -> 0
    save_high_score(p, 9000)  # e.g. written by another instance meanwhile
    g.scoring.add_points(100)
    g.save_high_score()
    assert load_high_score(p) == 9000


def test_collected_rivets_stay_collected_after_death(tmp_path):
    g = quiet_game(tmp_path, level_index=3)
    rx, surface = g.rivets[0]
    g.player.x, g.player.y = float(rx), float(surface - PLAYER_H)
    g.step(NO_INPUT)
    remaining = len(g.rivets)
    assert remaining == len(g.level.rivets) - 1
    g._die()
    run(g, DYING_FRAMES)
    assert g.state == State.PLAYING
    assert len(g.rivets) == remaining
