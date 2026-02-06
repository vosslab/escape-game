"""
Achievement persistence and unlock evaluation helpers.
"""

import json
import pathlib


ACHIEVEMENT_DEFS = {
	"first_bite": {
		"title": "First Bite",
		"description": "Eat your first good food.",
	},
	"ate_10_good_food": {
		"title": "Hungry",
		"description": "Eat 10 good food across all runs.",
	},
	"ate_25_good_food": {
		"title": "Feast",
		"description": "Eat 25 good food across all runs.",
	},
	"ate_50_good_food": {
		"title": "Glutton",
		"description": "Eat 50 good food across all runs.",
	},
	"longest_10_snake": {
		"title": "Longest 10",
		"description": "Reach snake length 10.",
	},
	"longest_20_snake": {
		"title": "Longest 20",
		"description": "Reach snake length 20.",
	},
	"longest_30_snake": {
		"title": "Longest 30",
		"description": "Reach snake length 30.",
	},
	"clear_level_1": {
		"title": "Level Clear I",
		"description": "Complete 1 level.",
	},
	"clear_level_3": {
		"title": "Level Clear III",
		"description": "Complete 3 levels.",
	},
	"clear_level_5": {
		"title": "Level Clear V",
		"description": "Complete 5 levels.",
	},
	"speed_runner": {
		"title": "Speed Runner",
		"description": "Clear a level quickly.",
	},
	"untouchable": {
		"title": "Untouchable",
		"description": "Clear a level without eating bad food.",
	},
	"risk_taker": {
		"title": "Risk Taker",
		"description": "Eat 3 bad foods in a level and still clear it.",
	},
	"wall_dancer": {
		"title": "Wall Dancer",
		"description": "Stay adjacent to walls for many ticks.",
	},
	"marathon": {
		"title": "Marathon",
		"description": "Survive 500 ticks total.",
	},
	"no_pause": {
		"title": "No Pause",
		"description": "Clear a level without pausing.",
	},
	"comeback": {
		"title": "Comeback",
		"description": "Reach length 2 and still clear a level.",
	},
	"perfection": {
		"title": "Perfection",
		"description": "Clear a level with no bad food and no wall-adjacent ticks.",
	},
}


STATS_KEYS = (
	"total_good_food",
	"total_bad_food",
	"best_length",
	"levels_completed",
	"levels_completed_fast",
	"levels_completed_without_bad_food",
	"levels_completed_with_risky_bad_food",
	"levels_completed_without_pause",
	"levels_completed_after_comeback",
	"perfect_levels_completed",
	"wall_adjacent_ticks",
	"ticks_survived",
)


#============================================
def default_state() -> dict[str, object]:
	"""
	Create a default achievement state object.
	"""
	stats = {}
	for key_name in STATS_KEYS:
		stats[key_name] = 0
	return {
		"stats": stats,
		"unlocked": [],
	}


#============================================
def default_file_path() -> pathlib.Path:
	"""
	Return the default on-disk achievement file path.
	"""
	return pathlib.Path(__file__).resolve().parent.parent / "snake_achievements.json"


#============================================
def normalize_state(raw_state: dict[str, object] | None) -> dict[str, object]:
	"""
	Normalize loaded data into the expected schema.
	"""
	state = default_state()
	if not isinstance(raw_state, dict):
		return state
	raw_stats = raw_state.get("stats")
	if isinstance(raw_stats, dict):
		for key_name in STATS_KEYS:
			value = raw_stats.get(key_name, 0)
			if isinstance(value, int) and value >= 0:
				state["stats"][key_name] = value
	raw_unlocked = raw_state.get("unlocked")
	if isinstance(raw_unlocked, list):
		unlocked_values = []
		for value in raw_unlocked:
			if not isinstance(value, str):
				continue
			if value not in ACHIEVEMENT_DEFS:
				continue
			if value in unlocked_values:
				continue
			unlocked_values.append(value)
		state["unlocked"] = unlocked_values
	return state


#============================================
def load_state(file_path: pathlib.Path) -> dict[str, object]:
	"""
	Load achievement state from disk.
	"""
	if not file_path.exists():
		return default_state()
	try:
		with file_path.open("r", encoding="utf-8") as handle:
			raw_state = json.load(handle)
	except (OSError, ValueError):
		return default_state()
	return normalize_state(raw_state)


#============================================
def save_state(file_path: pathlib.Path, state: dict[str, object]) -> None:
	"""
	Save achievement state to disk.
	"""
	normalized = normalize_state(state)
	try:
		with file_path.open("w", encoding="utf-8") as handle:
			json.dump(normalized, handle, indent=2, sort_keys=True)
			handle.write("\n")
	except OSError:
		return


#============================================
def evaluate_new_unlocks(state: dict[str, object]) -> list[str]:
	"""
	Return newly unlocked achievement keys for the current state.
	"""
	stats = state["stats"]
	unlocked_set = set(state["unlocked"])
	new_keys = []

	def maybe_unlock(key_name: str, condition: bool) -> None:
		if not condition:
			return
		if key_name in unlocked_set:
			return
		new_keys.append(key_name)

	maybe_unlock("first_bite", stats["total_good_food"] >= 1)
	maybe_unlock("ate_10_good_food", stats["total_good_food"] >= 10)
	maybe_unlock("ate_25_good_food", stats["total_good_food"] >= 25)
	maybe_unlock("ate_50_good_food", stats["total_good_food"] >= 50)
	maybe_unlock("longest_10_snake", stats["best_length"] >= 10)
	maybe_unlock("longest_20_snake", stats["best_length"] >= 20)
	maybe_unlock("longest_30_snake", stats["best_length"] >= 30)
	maybe_unlock("clear_level_1", stats["levels_completed"] >= 1)
	maybe_unlock("clear_level_3", stats["levels_completed"] >= 3)
	maybe_unlock("clear_level_5", stats["levels_completed"] >= 5)
	maybe_unlock("speed_runner", stats["levels_completed_fast"] >= 1)
	maybe_unlock(
		"untouchable",
		stats["levels_completed_without_bad_food"] >= 1,
	)
	maybe_unlock(
		"risk_taker",
		stats["levels_completed_with_risky_bad_food"] >= 1,
	)
	maybe_unlock("wall_dancer", stats["wall_adjacent_ticks"] >= 50)
	maybe_unlock("marathon", stats["ticks_survived"] >= 500)
	maybe_unlock("no_pause", stats["levels_completed_without_pause"] >= 1)
	maybe_unlock("comeback", stats["levels_completed_after_comeback"] >= 1)
	maybe_unlock("perfection", stats["perfect_levels_completed"] >= 1)

	return new_keys


#============================================
def add_unlocks(state: dict[str, object], keys: list[str]) -> list[str]:
	"""
	Add new unlock keys to state and return those applied.
	"""
	if not keys:
		return []
	applied_keys = []
	for key_name in keys:
		if key_name not in ACHIEVEMENT_DEFS:
			continue
		if key_name in state["unlocked"]:
			continue
		state["unlocked"].append(key_name)
		applied_keys.append(key_name)
	return applied_keys
