"""
Tests for difficulty profiles and core room setup.
"""

import snake_game.app
import snake_textual
from snake_test_helpers import build_test_app


#============================================
def test_apply_difficulty_profiles() -> None:
	"""
	Verify easy, medium, and hard mode settings.
	"""
	app = snake_textual.SnakeGameApp()

	app.apply_difficulty("easy")
	assert app.difficulty_name == "Easy"
	assert app.safe_food_spawns is True
	assert app.has_bad_food is False
	assert app.bad_food_shrink_steps == 1
	assert app.wall_growth_divisor == 0
	assert app.wall_group_min == 1
	assert app.wall_group_max == 2
	assert app.tick_divider == 2

	app.apply_difficulty("medium")
	assert app.difficulty_name == "Medium"
	assert app.safe_food_spawns is False
	assert app.has_bad_food is True
	assert app.bad_food_shrink_steps == 1
	assert app.wall_growth_divisor == 5
	assert app.wall_group_min == 2
	assert app.wall_group_max == 3
	assert app.tick_divider == 2

	app.apply_difficulty("hard")
	assert app.difficulty_name == "Hard"
	assert app.safe_food_spawns is False
	assert app.has_bad_food is True
	assert app.bad_food_shrink_steps == 2
	assert app.wall_growth_divisor == 3
	assert app.wall_group_min == 3
	assert app.wall_group_max == 4
	assert app.tick_divider == 1


#============================================
def test_recenter_room_uses_max_bounds() -> None:
	"""
	Room should be centered inside max board size.
	"""
	app = build_test_app()
	assert app.room_left == 10
	assert app.room_top == 6
	assert app.get_room_bounds() == (10, 6, 30, 18)


#============================================
def test_easy_mode_places_only_good_food() -> None:
	"""
	Easy mode should disable bad food placement.
	"""
	app = build_test_app("easy")
	app.place_food_items()
	assert app.good_food != (-1, -1)
	assert app.bad_food == (-1, -1)


#============================================
def test_initial_wall_group_range_is_used_on_reset(monkeypatch) -> None:
	"""
	Reset should sample initial wall groups from the difficulty range.
	"""
	app = snake_textual.SnakeGameApp()
	app.max_board_width = 40
	app.max_board_height = 24
	monkeypatch.setattr(app, "get_max_board_size", lambda: (40, 24))

	recorded_args = []

	def fake_randint(low_value: int, high_value: int) -> int:
		recorded_args.append((low_value, high_value))
		return high_value

	monkeypatch.setattr(snake_game.app.random, "randint", fake_randint)
	app.apply_difficulty("medium")
	app.reset_game_state()
	assert recorded_args[-1] == (2, 3)
	assert app.initial_wall_groups == 3
