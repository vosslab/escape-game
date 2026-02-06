"""
Tests for room growth, floor style stability, and wall anchoring.
"""

from snake_test_helpers import build_test_app


#============================================
def test_grow_field_prefers_width_when_terminal_is_wide() -> None:
	"""
	Percentage growth should favor width on wider terminals.
	"""
	app = build_test_app()
	app.board_width = 20
	app.board_height = 12
	app.max_board_width = 60
	app.max_board_height = 24
	app.recenter_room()

	app.grow_field()

	assert app.board_width == 22
	assert app.board_height == 12
	assert app.get_room_bounds() == (19, 6, 41, 18)


#============================================
def test_walls_visible_initially() -> None:
	"""
	Start room should show at least one interior wall.
	"""
	app = build_test_app("easy")
	app.board_width = 12
	app.board_height = 8
	app.recenter_room()
	app.update_walls()
	assert len(app.walls) > 0


#============================================
def test_floor_coloring_stays_stable_with_growth() -> None:
	"""
	Floor checkerboard phase should remain stable for existing world cells.
	"""
	app = build_test_app("easy")
	app.max_board_width = 60
	app.max_board_height = 30
	app.recenter_room()
	left_before, top_before, right_before, bottom_before = app.get_room_bounds()
	before_styles = {}
	for world_y in range(top_before, bottom_before):
		for world_x in range(left_before, right_before):
			before_styles[(world_x, world_y)] = app.field_style(world_x, world_y)

	app.grow_field()

	left_after, top_after, right_after, bottom_after = app.get_room_bounds()
	assert left_after <= left_before
	assert top_after <= top_before
	assert right_after >= right_before
	assert bottom_after >= bottom_before

	for world_cell, style_before in before_styles.items():
		world_x, world_y = world_cell
		assert left_after <= world_x < right_after
		assert top_after <= world_y < bottom_after
		assert app.field_style(world_x, world_y) == style_before


#============================================
def test_existing_walls_do_not_move_with_growth() -> None:
	"""
	Existing wall coordinates should remain fixed after playfield growth.
	"""
	app = build_test_app("easy")
	app.max_board_width = 60
	app.max_board_height = 30
	app.update_walls()
	walls_before_growth = set(app.all_walls)

	app.grow_field()
	app.update_walls()

	assert app.all_walls == walls_before_growth


#============================================
def test_growth_eventually_increases_height() -> None:
	"""
	Growth should increase height as well as width when both can grow.
	"""
	app = build_test_app("easy")
	app.max_board_width = 100
	app.max_board_height = 40
	start_height = app.board_height
	for _ in range(8):
		app.grow_field()
	assert app.board_height > start_height
