"""
Snake game package exports.
"""

from snake_game.app import SnakeGameApp, is_opposite_direction
from snake_game.cli import parse_args

__all__ = ["SnakeGameApp", "is_opposite_direction", "parse_args"]
