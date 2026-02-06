"""
CLI helpers for the snake game.
"""

import argparse


#============================================
def parse_args() -> argparse.Namespace:
	"""
	Parse CLI arguments for the snake game.
	"""
	parser = argparse.ArgumentParser(
		description="Run a terminal snake game with optional difficulty preset.",
	)
	parser.add_argument(
		"-d",
		"--difficulty",
		choices=("easy", "medium", "hard"),
		default=None,
		help="Start directly in a difficulty mode; if omitted, show the start menu.",
	)
	args = parser.parse_args()
	return args
