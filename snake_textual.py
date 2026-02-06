#!/usr/bin/env python3
"""
Terminal snake game entrypoint.
"""

from snake_game import constants
from snake_game.app import SnakeGameApp, is_opposite_direction
from snake_game.cli import parse_args

TICK_SECONDS = constants.TICK_SECONDS
__all__ = [
	"SnakeGameApp",
	"is_opposite_direction",
	"parse_args",
	"TICK_SECONDS",
	"main",
]


#============================================
def main() -> None:
	"""
	Run the snake app.
	"""
	args = parse_args()
	app = SnakeGameApp(start_difficulty=args.difficulty)
	app.run()


if __name__ == "__main__":
	main()
