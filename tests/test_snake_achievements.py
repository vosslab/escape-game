"""
Tests for achievement state evaluation and app-level stat updates.
"""

import snake_game.achievements
from snake_test_helpers import build_test_app


#============================================
def test_achievement_unlock_thresholds() -> None:
	"""
	Unlock checks should trigger expected keys at thresholds.
	"""
	state = snake_game.achievements.default_state()
	state["stats"]["total_good_food"] = 50
	state["stats"]["best_length"] = 30
	state["stats"]["levels_completed"] = 5
	state["stats"]["levels_completed_fast"] = 1
	state["stats"]["levels_completed_without_bad_food"] = 1
	state["stats"]["levels_completed_with_risky_bad_food"] = 1
	state["stats"]["levels_completed_without_pause"] = 1
	state["stats"]["levels_completed_after_comeback"] = 1
	state["stats"]["perfect_levels_completed"] = 1
	state["stats"]["wall_adjacent_ticks"] = 50
	state["stats"]["ticks_survived"] = 500
	new_keys = snake_game.achievements.evaluate_new_unlocks(state)
	assert "first_bite" in new_keys
	assert "ate_50_good_food" in new_keys
	assert "longest_30_snake" in new_keys
	assert "clear_level_5" in new_keys
	assert "speed_runner" in new_keys
	assert "untouchable" in new_keys
	assert "risk_taker" in new_keys
	assert "wall_dancer" in new_keys
	assert "marathon" in new_keys
	assert "no_pause" in new_keys
	assert "comeback" in new_keys
	assert "perfection" in new_keys


#============================================
def test_achievement_unlocks_not_duplicated() -> None:
	"""
	Adding unlocks should not duplicate existing entries.
	"""
	state = snake_game.achievements.default_state()
	state["unlocked"] = ["first_bite"]
	applied = snake_game.achievements.add_unlocks(
		state,
		["first_bite", "longest_10_snake"],
	)
	assert applied == ["longest_10_snake"]
	assert state["unlocked"] == ["first_bite", "longest_10_snake"]


#============================================
def test_app_good_food_updates_persistent_stats() -> None:
	"""
	Eating good food should update persisted achievement stats.
	"""
	app = build_test_app("easy")
	app.tick_divider = 1
	head = app.snake[0]
	app.level_food_goal = 5
	app.level_food_progress = 0
	app.good_food = (head[0] + 1, head[1])
	app.bad_food = (-1, -1)
	app.direction = (1, 0)
	app.pending_direction = (1, 0)
	food_before = app.achievement_state["stats"]["total_good_food"]
	best_before = app.achievement_state["stats"]["best_length"]

	app.game_tick()

	assert app.achievement_state["stats"]["total_good_food"] == food_before + 1
	assert app.achievement_state["stats"]["best_length"] >= best_before
