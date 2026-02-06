"""
Core snake game application.
"""

import random

import rich.text
import textual.app
import textual.binding
import textual.containers
import textual.widgets

import snake_game.achievements
from snake_game import constants


#============================================
def is_opposite_direction(
	current_direction: tuple[int, int],
	new_direction: tuple[int, int],
) -> bool:
	"""
	Check whether two directions are exact opposites.
	"""
	return (
		current_direction[0] == -new_direction[0]
		and current_direction[1] == -new_direction[1]
	)


#============================================
class SnakeGameApp(textual.app.App):
	"""
	A terminal snake game using textual widgets.
	"""

	CSS = """
	Screen {
		align: center middle;
		padding: 0 0;
	}
	#game {
		width: auto;
		height: auto;
	}
	#status {
		padding: 0 0 1 0;
	}
	#board {
		width: auto;
		height: auto;
	}
	"""

	BINDINGS = [
		textual.binding.Binding("up,w", "move_up", show=False),
		textual.binding.Binding("down,s", "move_down", show=False),
		textual.binding.Binding("left,a", "move_left", show=False),
		textual.binding.Binding("right,d", "move_right", show=False),
		textual.binding.Binding("1,e", "select_easy", show=False),
		textual.binding.Binding("2,m", "select_medium", show=False),
		textual.binding.Binding("3,h", "select_hard", show=False),
		textual.binding.Binding("space", "toggle_pause", show=False),
		textual.binding.Binding("r", "restart", show=False),
		textual.binding.Binding("q,escape", "quit", show=False),
	]
	SPEED_RUNNER_TICK_LIMIT = 200

	def __init__(
		self,
		start_difficulty: str | None = None,
		persist_achievements: bool = True,
	) -> None:
		"""
		Initialize app state.
		"""
		super().__init__()
		self.start_difficulty: str | None = start_difficulty
		self.persist_achievements: bool = persist_achievements
		self.achievement_file_path = snake_game.achievements.default_file_path()
		self.achievement_state = snake_game.achievements.default_state()
		if self.persist_achievements:
			self.achievement_state = snake_game.achievements.load_state(
				self.achievement_file_path,
			)
		self.max_board_width: int = constants.INITIAL_BOARD_WIDTH
		self.max_board_height: int = constants.INITIAL_BOARD_HEIGHT
		self.board_width: int = constants.INITIAL_BOARD_WIDTH
		self.board_height: int = constants.INITIAL_BOARD_HEIGHT
		self.room_left: int = 0
		self.room_top: int = 0
		self.growth_axis: int = 0
		self.width_growth_streak: int = 0
		self.tick_divider: int = 2
		self.tick_cycle: int = 0
		self.in_menu: bool = True
		self.difficulty_name: str = "Easy"
		self.safe_food_spawns: bool = constants.DEFAULT_SAFE_FOOD
		self.has_bad_food: bool = False
		self.bad_food_shrink_steps: int = 1
		self.base_wall_growth_divisor: int = 0
		self.wall_growth_divisor: int = 0
		self.base_wall_group_min: int = 1
		self.base_wall_group_max: int = 2
		self.wall_group_min: int = 1
		self.wall_group_max: int = 2
		self.base_level_goal: int = 3
		self.initial_wall_groups: int = 1
		self.level_number: int = 1
		self.level_food_goal: int = 3
		self.level_food_progress: int = 0
		self.exit_gate: tuple[int, int] = (-1, -1)
		self.exit_gate_open: bool = False
		self.level_tick_count: int = 0
		self.level_bad_food_eaten: int = 0
		self.level_had_pause: bool = False
		self.level_reached_length_two: bool = False
		self.level_wall_adjacent_ticks: int = 0
		self.tick_save_counter: int = 0
		self.snake: list[tuple[int, int]] = []
		self.all_walls: set[tuple[int, int]] = set()
		self.walls: set[tuple[int, int]] = set()
		self.direction: tuple[int, int] = (1, 0)
		self.pending_direction: tuple[int, int] = (1, 0)
		self.good_food: tuple[int, int] = (0, 0)
		self.bad_food: tuple[int, int] = (0, 0)
		self.score: int = 0
		self.paused: bool = False
		self.game_over: bool = False
		self.status_message: str = ""
		self.status_widget: textual.widgets.Static | None = None
		self.board_widget: textual.widgets.Static | None = None

	def compose(self) -> textual.app.ComposeResult:
		"""
		Build the screen layout.
		"""
		with textual.containers.Vertical(id="game"):
			yield textual.widgets.Static(id="status")
			yield textual.widgets.Static(id="board")

	def on_mount(self) -> None:
		"""
		Set up widgets and start the game loop.
		"""
		self.status_widget = self.query_one("#status", textual.widgets.Static)
		self.board_widget = self.query_one("#board", textual.widgets.Static)
		if self.start_difficulty is None:
			self.show_start_menu()
		else:
			self.start_game(self.start_difficulty)
		self.set_interval(constants.TICK_SECONDS, self.game_tick)

	def show_start_menu(self) -> None:
		"""
		Show difficulty menu before the first run.
		"""
		self.in_menu = True
		self.paused = False
		self.game_over = False
		self.status_message = ""
		self.refresh_ui()

	def apply_difficulty(self, level: str) -> None:
		"""
		Apply difficulty configuration.
		"""
		if level == "hard":
			self.difficulty_name = "Hard"
			self.safe_food_spawns = False
			self.has_bad_food = True
			self.bad_food_shrink_steps = 2
			self.base_wall_growth_divisor = 3
			self.base_wall_group_min = 3
			self.base_wall_group_max = 4
			self.base_level_goal = 5
			self.tick_divider = 1
		elif level == "medium":
			self.difficulty_name = "Medium"
			self.safe_food_spawns = False
			self.has_bad_food = True
			self.bad_food_shrink_steps = 1
			self.base_wall_growth_divisor = 5
			self.base_wall_group_min = 2
			self.base_wall_group_max = 3
			self.base_level_goal = 4
			self.tick_divider = 2
		else:
			self.difficulty_name = "Easy"
			self.safe_food_spawns = True
			self.has_bad_food = False
			self.bad_food_shrink_steps = 1
			self.base_wall_growth_divisor = 0
			self.base_wall_group_min = 1
			self.base_wall_group_max = 2
			self.base_level_goal = 3
			self.tick_divider = 2

		self.wall_growth_divisor = self.base_wall_growth_divisor
		self.wall_group_min = self.base_wall_group_min
		self.wall_group_max = self.base_wall_group_max

	def save_achievement_state(self) -> None:
		"""
		Persist achievements if enabled.
		"""
		if not self.persist_achievements:
			return
		snake_game.achievements.save_state(
			self.achievement_file_path,
			self.achievement_state,
		)

	def bump_stat(self, key_name: str, amount: int = 1, save: bool = False) -> None:
		"""
		Increment an achievement stat and optionally save immediately.
		"""
		self.achievement_state["stats"][key_name] += amount
		if save:
			self.save_achievement_state()

	def update_best_length_stat(self) -> None:
		"""
		Update persistent best-length metric.
		"""
		best_length = self.achievement_state["stats"]["best_length"]
		if len(self.snake) <= best_length:
			return
		self.achievement_state["stats"]["best_length"] = len(self.snake)
		self.save_achievement_state()

	def process_achievement_unlocks(self) -> None:
		"""
		Check and apply newly unlocked achievements.
		"""
		new_keys = snake_game.achievements.evaluate_new_unlocks(self.achievement_state)
		applied_keys = snake_game.achievements.add_unlocks(self.achievement_state, new_keys)
		if not applied_keys:
			return
		self.save_achievement_state()
		titles = []
		for key_name in applied_keys:
			titles.append(snake_game.achievements.ACHIEVEMENT_DEFS[key_name]["title"])
		self.status_message = f"Achievement unlocked: {', '.join(titles)}"

	def start_game(self, level: str) -> None:
		"""
		Start a new game for the chosen difficulty.
		"""
		self.apply_difficulty(level)
		self.in_menu = False
		self.level_number = 1
		self.reset_game_state()

	def action_select_easy(self) -> None:
		"""Start game in easy mode when menu is visible."""
		if not self.in_menu:
			return
		self.start_game("easy")

	def action_select_medium(self) -> None:
		"""Start game in medium mode when menu is visible."""
		if not self.in_menu:
			return
		self.start_game("medium")

	def action_select_hard(self) -> None:
		"""Start game in hard mode when menu is visible."""
		if not self.in_menu:
			return
		self.start_game("hard")

	def reset_game_state(self) -> None:
		"""
		Reset game state to a fresh run.
		"""
		level_extra = self.level_number - 1
		self.wall_group_min = min(4, self.base_wall_group_min + level_extra)
		self.wall_group_max = min(4, self.base_wall_group_max + level_extra)
		if self.wall_group_min > self.wall_group_max:
			self.wall_group_min = self.wall_group_max
		if self.base_wall_growth_divisor > 0:
			self.wall_growth_divisor = max(1, self.base_wall_growth_divisor - level_extra)
		else:
			self.wall_growth_divisor = 0
		self.level_food_goal = self.base_level_goal + level_extra
		self.level_food_progress = 0
		self.exit_gate = (-1, -1)
		self.exit_gate_open = False
		self.level_tick_count = 0
		self.level_bad_food_eaten = 0
		self.level_had_pause = False
		self.level_reached_length_two = False
		self.level_wall_adjacent_ticks = 0
		self.tick_save_counter = 0

		max_width, max_height = self.get_max_board_size()
		self.max_board_width = max_width
		self.max_board_height = max_height
		self.board_width = min(constants.INITIAL_BOARD_WIDTH, self.max_board_width)
		self.board_height = min(constants.INITIAL_BOARD_HEIGHT, self.max_board_height)
		self.recenter_room()
		self.growth_axis = 0
		self.width_growth_streak = 0
		self.tick_cycle = 0
		self.initial_wall_groups = random.randint(
			self.wall_group_min,
			self.wall_group_max,
		)
		center_x = self.max_board_width // 2
		center_y = self.max_board_height // 2
		self.snake = [
			(center_x, center_y),
			(center_x - 1, center_y),
			(center_x - 2, center_y),
		]
		self.update_best_length_stat()
		self.direction = (1, 0)
		self.pending_direction = (1, 0)
		self.paused = False
		self.game_over = False
		self.status_message = ""
		self.update_walls()
		self.place_food_items()
		self.refresh_ui()

	def recenter_room(self) -> None:
		"""
		Center the current room inside the maximum terminal-fit board.
		"""
		self.room_left = max(0, (self.max_board_width - self.board_width) // 2)
		self.room_top = max(0, (self.max_board_height - self.board_height) // 2)

	def get_room_bounds(self) -> tuple[int, int, int, int]:
		"""
		Get inclusive-exclusive room bounds in world coordinates.
		"""
		left = self.room_left
		top = self.room_top
		right = left + self.board_width
		bottom = top + self.board_height
		return (left, top, right, bottom)

	def get_max_board_size(self) -> tuple[int, int]:
		"""
		Get the largest board that fits inside the current terminal.
		"""
		screen_width = max(self.size.width, constants.MIN_BOARD_WIDTH + 4)
		screen_height = max(self.size.height, constants.MIN_BOARD_HEIGHT + 6)
		max_width = max(constants.MIN_BOARD_WIDTH, screen_width - 4)
		max_height = max(constants.MIN_BOARD_HEIGHT, screen_height - 6)
		return (max_width, max_height)

	def calculate_wall_cells(self) -> set[tuple[int, int]]:
		"""
		Build interior wall cells that grow as the snake gets longer.
		"""
		walls: set[tuple[int, int]] = set()
		growth_units = 0
		if self.wall_growth_divisor > 0:
			growth_units = max(0, len(self.snake) - 3) // self.wall_growth_divisor
		group_count = min(4, self.initial_wall_groups + growth_units)
		center_x = self.max_board_width // 2
		center_y = self.max_board_height // 2

		horizontal_span = 3 + growth_units
		max_horizontal_span = max(3, (self.max_board_width // 2) - 2)
		horizontal_span = min(horizontal_span, max_horizontal_span)
		vertical_height = 2 + (growth_units // 2)
		max_vertical_height = max(2, (self.max_board_height // 2) - 3)
		vertical_height = min(vertical_height, max_vertical_height)
		upper_y = max(1, center_y - 3)
		lower_y = min(self.max_board_height - 2, center_y + 3)
		left_x = max(1, center_x - 5)
		right_x = min(self.max_board_width - 2, center_x + 5)
		wall_groups = [
			[(center_x - offset - 1, upper_y) for offset in range(horizontal_span)],
			[(center_x + offset + 1, lower_y) for offset in range(horizontal_span)],
			[(left_x, center_y - offset - 2) for offset in range(vertical_height)]
			+ [(left_x, center_y + offset + 2) for offset in range(vertical_height)],
			[(right_x, center_y - offset - 2) for offset in range(vertical_height)]
			+ [(right_x, center_y + offset + 2) for offset in range(vertical_height)],
		]
		for group in wall_groups[:group_count]:
			for cell in group:
				x_pos, y_pos = cell
				if x_pos < 1 or y_pos < 1:
					continue
				if x_pos >= self.max_board_width - 1 or y_pos >= self.max_board_height - 1:
					continue
				walls.add(cell)

		return walls

	def update_walls(self) -> None:
		"""
		Refresh wall locations based on board size and snake length.
		"""
		self.all_walls = self.calculate_wall_cells()
		left, top, right, bottom = self.get_room_bounds()
		visible_walls: set[tuple[int, int]] = set()
		for wall in self.all_walls:
			x_pos, y_pos = wall
			if x_pos < left or x_pos >= right:
				continue
			if y_pos < top or y_pos >= bottom:
				continue
			visible_walls.add(wall)
		self.walls = visible_walls

	def place_one_food(
		self,
		blocked_cells: set[tuple[int, int]],
	) -> tuple[int, int]:
		"""
		Place one food item in a free board cell.
		"""
		open_cells: list[tuple[int, int]] = []
		safe_cells: list[tuple[int, int]] = []
		left, top, right, bottom = self.get_room_bounds()
		for y_pos in range(top, bottom):
			for x_pos in range(left, right):
				cell = (x_pos, y_pos)
				if cell in blocked_cells:
					continue
				open_cells.append(cell)
				if not self.food_touches_wall(cell):
					safe_cells.append(cell)
		if self.safe_food_spawns and safe_cells:
			return random.choice(safe_cells)
		if not open_cells:
			return (-1, -1)
		return random.choice(open_cells)

	def food_touches_wall(self, cell: tuple[int, int]) -> bool:
		"""
		Check whether a food cell touches outer or interior walls.
		"""
		x_pos, y_pos = cell
		left, top, right, bottom = self.get_room_bounds()
		if (
			x_pos == left
			or y_pos == top
			or x_pos == right - 1
			or y_pos == bottom - 1
		):
			return True
		for y_delta in (-1, 0, 1):
			for x_delta in (-1, 0, 1):
				if x_delta == 0 and y_delta == 0:
					continue
				if (x_pos + x_delta, y_pos + y_delta) in self.walls:
					return True
		return False

	def place_food_items(self) -> None:
		"""
		Place good and bad food in free board cells.
		"""
		used_cells = set(self.snake)
		base_blocked_cells = used_cells | self.walls
		self.good_food = self.place_one_food(base_blocked_cells)
		if self.good_food == (-1, -1):
			self.game_over = True
			self.status_message = "You win. Press r to restart."
			return
		if not self.has_bad_food:
			self.bad_food = (-1, -1)
			return
		bad_blocked_cells = set(base_blocked_cells)
		bad_blocked_cells.add(self.good_food)
		self.bad_food = self.place_one_food(bad_blocked_cells)

	def open_exit_gate(self) -> None:
		"""
		Open an exit gate for finishing the current level.
		"""
		blocked_cells = set(self.snake) | self.walls
		gate_cell = self.place_one_food(blocked_cells)
		if gate_cell == (-1, -1):
			self.game_over = True
			self.status_message = "No room for exit gate. Press r to restart."
			return
		self.exit_gate = gate_cell
		self.exit_gate_open = True
		self.good_food = (-1, -1)
		self.bad_food = (-1, -1)
		self.status_message = f"Exit gate open. Reach E to clear level {self.level_number}."

	def advance_level(self) -> None:
		"""
		Advance to the next level while keeping score.
		"""
		self.level_number += 1
		keep_score = self.score
		self.bump_stat("levels_completed")
		if self.level_tick_count <= self.SPEED_RUNNER_TICK_LIMIT:
			self.bump_stat("levels_completed_fast")
		if self.level_bad_food_eaten == 0:
			self.bump_stat("levels_completed_without_bad_food")
		if self.level_bad_food_eaten >= 3:
			self.bump_stat("levels_completed_with_risky_bad_food")
		if not self.level_had_pause:
			self.bump_stat("levels_completed_without_pause")
		if self.level_reached_length_two:
			self.bump_stat("levels_completed_after_comeback")
		if self.level_bad_food_eaten == 0 and self.level_wall_adjacent_ticks == 0:
			self.bump_stat("perfect_levels_completed")
		self.save_achievement_state()
		self.process_achievement_unlocks()
		self.reset_game_state()
		self.score = keep_score
		self.status_message = f"Level {self.level_number} started."

	def is_head_adjacent_to_wall(self, head_pos: tuple[int, int]) -> bool:
		"""
		Check whether the head is adjacent to boundary or interior walls.
		"""
		x_pos, y_pos = head_pos
		left, top, right, bottom = self.get_room_bounds()
		if (
			x_pos == left + 1
			or x_pos == right - 2
			or y_pos == top + 1
			or y_pos == bottom - 2
		):
			return True
		neighbor_offsets = [(-1, 0), (1, 0), (0, -1), (0, 1)]
		for x_delta, y_delta in neighbor_offsets:
			neighbor = (x_pos + x_delta, y_pos + y_delta)
			if neighbor in self.walls:
				return True
		return False

	def grow_field(self) -> None:
		"""
		Increase board size after food is eaten, up to terminal limits.
		"""
		self.board_width = min(self.board_width, self.max_board_width)
		self.board_height = min(self.board_height, self.max_board_height)
		growth_steps = 2
		for _ in range(growth_steps):
			can_grow_width = self.board_width < self.max_board_width
			can_grow_height = self.board_height < self.max_board_height
			if not can_grow_width and not can_grow_height:
				self.recenter_room()
				return
			if can_grow_width and not can_grow_height:
				self.board_width += 1
				self.growth_axis = 1
				self.width_growth_streak += 1
				continue
			if can_grow_height and not can_grow_width:
				self.board_height += 1
				self.growth_axis = 0
				self.width_growth_streak = 0
				continue

			width_fill = self.board_width / self.max_board_width
			height_fill = self.board_height / self.max_board_height
			if self.width_growth_streak >= 2:
				self.board_height += 1
				self.growth_axis = 0
				self.width_growth_streak = 0
				continue
			if width_fill < height_fill:
				self.board_width += 1
				self.growth_axis = 1
				self.width_growth_streak += 1
				continue
			if height_fill < width_fill:
				self.board_height += 1
				self.growth_axis = 0
				self.width_growth_streak = 0
				continue

			if self.growth_axis == 0:
				self.board_width += 1
				self.growth_axis = 1
				self.width_growth_streak += 1
			else:
				self.board_height += 1
				self.growth_axis = 0
				self.width_growth_streak = 0
		self.recenter_room()

	def request_direction(self, new_direction: tuple[int, int]) -> None:
		"""
		Queue a direction update if legal.
		"""
		if len(self.snake) > 1 and is_opposite_direction(self.direction, new_direction):
			return
		self.pending_direction = new_direction

	def action_move_up(self) -> None:
		"""Move up next tick."""
		self.request_direction((0, -1))

	def action_move_down(self) -> None:
		"""Move down next tick."""
		self.request_direction((0, 1))

	def action_move_left(self) -> None:
		"""Move left next tick."""
		self.request_direction((-1, 0))

	def action_move_right(self) -> None:
		"""Move right next tick."""
		self.request_direction((1, 0))

	def action_toggle_pause(self) -> None:
		"""
		Toggle paused mode.
		"""
		if self.game_over or self.in_menu:
			return
		self.paused = not self.paused
		if self.paused:
			self.level_had_pause = True
			self.status_message = "Paused. Press space to continue."
		else:
			self.status_message = ""
		self.refresh_ui()

	def action_restart(self) -> None:
		"""
		Restart the game.
		"""
		if self.in_menu:
			return
		self.save_achievement_state()
		self.level_number = 1
		self.score = 0
		self.reset_game_state()

	def game_tick(self) -> None:
		"""
		Advance the game by one tick.
		"""
		if self.in_menu or self.paused or self.game_over:
			return
		self.tick_cycle = (self.tick_cycle + 1) % self.tick_divider
		if self.tick_cycle != 0:
			return
		self.level_tick_count += 1
		self.bump_stat("ticks_survived")
		self.tick_save_counter += 1
		if self.tick_save_counter >= 20:
			self.process_achievement_unlocks()
			self.save_achievement_state()
			self.tick_save_counter = 0

		self.update_walls()
		self.direction = self.pending_direction
		old_length = len(self.snake)
		head_x, head_y = self.snake[0]
		delta_x, delta_y = self.direction
		next_head = (head_x + delta_x, head_y + delta_y)
		left, top, right, bottom = self.get_room_bounds()

		if (
			next_head[0] < left
			or next_head[0] >= right
			or next_head[1] < top
			or next_head[1] >= bottom
		):
			self.game_over = True
			self.status_message = "Game over: hit a wall. Press r to restart."
			self.refresh_ui()
			return

		if next_head in self.walls:
			self.game_over = True
			self.status_message = "Game over: hit an inside wall. Press r to restart."
			self.refresh_ui()
			return

		if next_head in self.snake:
			self.game_over = True
			self.status_message = "Game over: hit yourself. Press r to restart."
			self.refresh_ui()
			return

		self.snake.insert(0, next_head)
		self.update_best_length_stat()
		if self.is_head_adjacent_to_wall(next_head):
			self.level_wall_adjacent_ticks += 1
			self.bump_stat("wall_adjacent_ticks")
		if self.exit_gate_open and next_head == self.exit_gate:
			self.advance_level()
			self.refresh_ui()
			return
		if next_head == self.good_food:
			self.score += 1
			self.level_food_progress += 1
			self.bump_stat("total_good_food")
			self.save_achievement_state()
			self.grow_field()
			self.update_walls()
			if self.level_food_progress >= self.level_food_goal:
				self.open_exit_gate()
			else:
				self.place_food_items()
			self.process_achievement_unlocks()
		elif next_head == self.bad_food:
			self.level_bad_food_eaten += 1
			self.bump_stat("total_bad_food")
			target_length = max(2, old_length - self.bad_food_shrink_steps)
			while len(self.snake) > target_length:
				self.snake.pop()
			if len(self.snake) <= 2:
				self.level_reached_length_two = True
			self.update_walls()
			self.place_food_items()
		else:
			self.snake.pop()

		self.refresh_ui()

	def build_status_line(self) -> str:
		"""
		Create one-line status text.
		"""
		if self.in_menu:
			return (
				"Snake menu: choose difficulty\n"
				"1 or e = Easy (good food only, 1-2 walls, slow)\n"
				"2 or m = Medium (both foods, 2-3 walls, slow)\n"
				"3 or h = Hard (both foods, 3-4 walls, medium speed)\n"
				"Press a key to start."
			)
		base_text = (
			f"Score: {self.score}  Length: {len(self.snake)}  "
			f"Field: {self.board_width}x{self.board_height}  Walls: {len(self.walls)}  "
			f"Mode: {self.difficulty_name}  Level: {self.level_number}"
		)
		achievement_text = (
			f"Records: good food total {self.achievement_state['stats']['total_good_food']}, "
			f"best length {self.achievement_state['stats']['best_length']}"
		)
		food_text = "Food: good=* grow"
		if self.has_bad_food:
			food_text = "Food: good=* grow, bad=x shrink"
		objective_text = (
			f"Objective: eat {self.level_food_goal} good food, then reach E "
			f"({self.level_food_progress}/{self.level_food_goal})"
		)
		if self.exit_gate_open:
			objective_text = f"Objective: reach exit gate E to clear level {self.level_number}"
		controls_text = (
			f"{food_text}  {objective_text}  {achievement_text}  "
			"Controls: arrows or WASD, space pause, r restart, q quit"
		)
		if self.status_message:
			return f"{base_text}\n{controls_text}\n{self.status_message}"
		return f"{base_text}\n{controls_text}"

	def field_style(self, world_x: int, world_y: int) -> str:
		"""
		Return alternating field style anchored to world coordinates.
		"""
		if (world_x + world_y) % 2 == 0:
			return constants.FIELD_STYLE_A
		return constants.FIELD_STYLE_B

	def render_cell(self, symbol: str) -> str:
		"""
		Render one logical board cell at the configured display width.
		"""
		if symbol == constants.EMPTY_CELL:
			return " " * constants.CELL_WIDTH
		return symbol * constants.CELL_WIDTH

	def build_board_text(self) -> rich.text.Text:
		"""
		Render the game board using rich text styles.
		"""
		if self.in_menu:
			menu_text = rich.text.Text()
			menu_text.append("+-----------------------------+\n", style=constants.BORDER_STYLE)
			menu_text.append("|         S N A K E           |\n", style=constants.BORDER_STYLE)
			menu_text.append("+-----------------------------+\n", style=constants.BORDER_STYLE)
			menu_text.append("|  [1/e] Easy                 |\n", style=constants.FIELD_STYLE_A)
			menu_text.append("|  [2/m] Medium               |\n", style=constants.FIELD_STYLE_B)
			menu_text.append("|  [3/h] Hard                 |\n", style=constants.FIELD_STYLE_A)
			menu_text.append("+-----------------------------+", style=constants.BORDER_STYLE)
			return menu_text

		snake_body = set(self.snake[1:])
		board_text = rich.text.Text()
		border = "+" + ("-" * (self.board_width * constants.CELL_WIDTH)) + "+"
		board_text.append(border, style=constants.BORDER_STYLE)
		board_text.append("\n")
		left, top, right, bottom = self.get_room_bounds()
		for y_pos in range(top, bottom):
			board_text.append("|", style=constants.BORDER_STYLE)
			for x_pos in range(left, right):
				position = (x_pos, y_pos)
				if position == self.snake[0]:
					board_text.append(
						self.render_cell(constants.HEAD_CELL),
						style=constants.HEAD_STYLE,
					)
					continue
				if position == self.good_food:
					board_text.append(
						self.render_cell(constants.FOOD_CELL),
						style=constants.FOOD_STYLE,
					)
					continue
				if position == self.bad_food:
					board_text.append(
						self.render_cell(constants.BAD_FOOD_CELL),
						style=constants.BAD_FOOD_STYLE,
					)
					continue
				if self.exit_gate_open and position == self.exit_gate:
					board_text.append(
						self.render_cell(constants.EXIT_GATE_CELL),
						style=constants.EXIT_GATE_STYLE,
					)
					continue
				if position in self.walls:
					board_text.append(
						self.render_cell(constants.WALL_CELL),
						style=constants.WALL_STYLE,
					)
					continue
				if position in snake_body:
					board_text.append(
						self.render_cell(constants.BODY_CELL),
						style=constants.BODY_STYLE,
					)
					continue
				board_text.append(
					self.render_cell(constants.EMPTY_CELL),
					style=self.field_style(x_pos, y_pos),
				)
			board_text.append("|", style=constants.BORDER_STYLE)
			board_text.append("\n")
		board_text.append(border, style=constants.BORDER_STYLE)
		return board_text

	def refresh_ui(self) -> None:
		"""
		Update status and board widgets.
		"""
		if self.status_widget is not None:
			self.status_widget.update(self.build_status_line())
		if self.board_widget is not None:
			self.board_widget.update(self.build_board_text())
