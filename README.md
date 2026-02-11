# Snake terminal game

A colorized terminal snake game built with Python and the
[textual](https://github.com/Textualize/textual) TUI framework. Guide your
snake through an arena that grows as you eat, dodge interior walls that expand
with your length, and clear level after level to unlock persistent achievements.
Runs in any terminal emulator with color support.

## Gameplay

You control a snake (`@` head, `o` body) on a walled arena rendered in the
terminal. The goal each level is to eat enough good food to open the exit gate,
then reach the gate to advance.

- `*` **Good food** -- eat it to grow longer and score a point. The playfield
  expands toward the terminal edges each time you eat.
- `x` **Bad food** (medium and hard only) -- shrinks your snake. On hard mode it
  removes two segments instead of one.
- `#` **Interior walls** -- appear at the start of each level and grow in number
  and length as your snake gets longer. Hitting any wall ends the game.
- `E` **Exit gate** -- appears after you eat the level's food goal. Reach it to
  advance to the next level with a harder arena.

The game ends when you collide with a wall, the boundary, or yourself.

## Difficulty modes

| Mode   | Food types | Initial wall groups | Bad food shrink | Speed |
|--------|-----------|---------------------|-----------------|-------|
| Easy   | Good only | 1-2                 | --              | Slow  |
| Medium | Both      | 2-3                 | 1 segment       | Slow  |
| Hard   | Both      | 3-4                 | 2 segments      | Fast  |

Each successive level increases the food goal, the number of wall groups, and
wall growth rate regardless of difficulty.

## Achievements

Progress is saved to `snake_achievements.json` between sessions. Achievements
unlock automatically as you hit milestones:

- **Food milestones** -- First Bite (1), Hungry (10), Feast (25), Glutton (50)
- **Length milestones** -- Longest 10, Longest 20, Longest 30
- **Level milestones** -- Level Clear I (1), III (3), V (5)
- **Play style** -- Speed Runner (clear a level fast), Untouchable (no bad food
  eaten), Risk Taker (eat 3+ bad foods and still clear), Wall Dancer (50+
  wall-adjacent ticks), Marathon (500+ ticks survived), No Pause (clear without
  pausing), Comeback (shrink to length 2 and still clear), Perfection (clear
  with no bad food and no wall contact)

Unlocks are announced in the status bar during play.

## Quick start

```bash
python snake_textual.py
```

Choose a difficulty from the menu, or skip it with a flag:

```bash
python snake_textual.py --difficulty hard
```

## Controls

| Key              | Action             |
|------------------|--------------------|
| Arrow keys, WASD | Move               |
| Space            | Pause / resume     |
| `r`              | Restart            |
| `q`, Escape      | Quit               |
| `1`/`e`          | Easy (menu only)   |
| `2`/`m`          | Medium (menu only) |
| `3`/`h`          | Hard (menu only)   |

## Documentation

- [docs/CHANGELOG.md](docs/CHANGELOG.md): chronological record of changes
- [docs/AUTHORS.md](docs/AUTHORS.md): maintainers and contributors
- [docs/PYTHON_STYLE.md](docs/PYTHON_STYLE.md): Python formatting and lint conventions
- [docs/MARKDOWN_STYLE.md](docs/MARKDOWN_STYLE.md): Markdown writing rules
- [docs/REPO_STYLE.md](docs/REPO_STYLE.md): repo-wide organization and conventions

## Testing

```bash
pytest tests/
```

## License

GPLv3. See [LICENSE](LICENSE) for the full text.

## Maintainer

Neil Voss, https://bsky.app/profile/neilvosslab.bsky.social
