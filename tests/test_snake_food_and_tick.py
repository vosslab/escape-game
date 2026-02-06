"""
Tests for food placement and tick outcomes.
"""

import snake_game.app
import snake_textual
from snake_test_helpers import build_test_app


#============================================
def test_easy_food_spawn_avoids_walls(monkeypatch) -> None:
	"""
	Easy mode should prefer non-wall-adjacent food cells when available.
	"""
	app = build_test_app("easy")
	app.safe_food_spawns = True
	app.snake = []
	app.walls = {(3, 3)}
	app.room_left = 0
	app.room_top = 0
	app.board_width = 8
	app.board_height = 8
	monkeypatch.setattr(snake_game.app.random, "choice", lambda items: items[0])

	food = app.place_one_food(set())

	assert food != (0, 0)
	assert app.food_touches_wall(food) is False


#============================================
def test_medium_food_spawn_can_use_touching_cells(monkeypatch) -> None:
	"""
	Non-easy mode may place food in any open cell.
	"""
	app = build_test_app("medium")
	app.safe_food_spawns = False
	app.snake = []
	app.walls = set()
	app.room_left = 0
	app.room_top = 0
	app.board_width = 8
	app.board_height = 8
	monkeypatch.setattr(snake_game.app.random, "choice", lambda items: items[0])

	food = app.place_one_food(set())

	assert food == (0, 0)
	assert app.food_touches_wall(food) is True


#============================================
def test_bad_food_shrinks_without_speed_change() -> None:
	"""
	Eating bad food should shorten snake and keep tick speed constant.
	"""
	app = build_test_app("hard")
	original_tick = snake_textual.TICK_SECONDS
	head = app.snake[0]
	app.direction = (1, 0)
	app.pending_direction = (1, 0)
	app.good_food = (-1, -1)
	app.bad_food = (head[0] + 1, head[1])
	before_length = len(app.snake)

	app.game_tick()

	assert len(app.snake) == max(2, before_length - app.bad_food_shrink_steps)
	assert snake_textual.TICK_SECONDS == original_tick


#============================================
def test_slow_mode_processes_every_other_tick() -> None:
	"""
	Slow modes should only advance on every second timer callback.
	"""
	app = build_test_app("easy")
	head_before = app.snake[0]
	app.direction = (1, 0)
	app.pending_direction = (1, 0)
	app.good_food = (-1, -1)
	app.bad_food = (-1, -1)
	app.tick_divider = 2
	app.tick_cycle = 0

	app.game_tick()
	assert app.snake[0] == head_before

	app.game_tick()
	assert app.snake[0] == (head_before[0] + 1, head_before[1])


#============================================
def test_smoke_good_food_growth_keeps_wall_world_positions() -> None:
	"""
	Smoke test: one good-food tick grows field while wall world coordinates stay fixed.
	"""
	app = build_test_app("easy")
	app.max_board_width = 40
	app.max_board_height = 24
	app.tick_divider = 1
	app.update_walls()
	original_all_walls = set(app.all_walls)
	head = app.snake[0]
	app.direction = (1, 0)
	app.pending_direction = (1, 0)
	app.good_food = (head[0] + 1, head[1])
	app.bad_food = (-1, -1)
	before_width = app.board_width
	before_height = app.board_height

	app.game_tick()

	assert app.score == 1
	assert (app.board_width, app.board_height) != (before_width, before_height)
	assert app.all_walls == original_all_walls
	assert len(app.walls) > 0


#============================================
def test_exit_gate_opens_after_level_goal() -> None:
	"""
	Gate should open when good-food progress reaches the level goal.
	"""
	app = build_test_app("easy")
	app.tick_divider = 1
	head = app.snake[0]
	app.level_food_goal = 1
	app.level_food_progress = 0
	app.good_food = (head[0] + 1, head[1])
	app.bad_food = (-1, -1)
	app.direction = (1, 0)
	app.pending_direction = (1, 0)

	app.game_tick()

	assert app.exit_gate_open is True
	assert app.exit_gate != (-1, -1)
	assert app.good_food == (-1, -1)
	assert app.bad_food == (-1, -1)


#============================================
def test_entering_exit_gate_advances_level() -> None:
	"""
	Moving into the open gate should advance to the next level.
	"""
	app = build_test_app("easy")
	app.tick_divider = 1
	start_level = app.level_number
	app.exit_gate_open = True
	head = app.snake[0]
	app.exit_gate = (head[0] + 1, head[1])
	app.good_food = (-1, -1)
	app.bad_food = (-1, -1)
	app.direction = (1, 0)
	app.pending_direction = (1, 0)

	app.game_tick()

	assert app.level_number == start_level + 1
	assert app.exit_gate_open is False
	assert app.level_food_progress == 0
