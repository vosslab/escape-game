"""
Shared helpers for snake game tests.
"""

import snake_textual


#============================================
def build_test_app(level: str = "easy") -> snake_textual.SnakeGameApp:
	"""
	Create an app instance configured for deterministic logic tests.
	"""
	app = snake_textual.SnakeGameApp(
		start_difficulty=level,
		persist_achievements=False,
	)
	app.max_board_width = 40
	app.max_board_height = 24
	app.board_width = 20
	app.board_height = 12
	app.recenter_room()
	app.in_menu = False
	app.apply_difficulty(level)
	app.initial_wall_groups = app.wall_group_min
	center_x = app.max_board_width // 2
	center_y = app.max_board_height // 2
	app.snake = [
		(center_x, center_y),
		(center_x - 1, center_y),
		(center_x - 2, center_y),
	]
	app.direction = (1, 0)
	app.pending_direction = (1, 0)
	app.score = 0
	app.paused = False
	app.game_over = False
	app.status_message = ""
	app.update_walls()
	return app
