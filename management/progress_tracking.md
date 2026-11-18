<!--
==============================================================================
Actual Progress Tracking vs Timeline

Responsibility:
- Track day-to-day progress compared against the original schedule.
- Document velocity, delays, adjustments made, and sprint retrospectives.

Assigned Developer:
- P1 & P2
==============================================================================
-->
# P2-Config Module Handoff (`pacman/config/loader.py`)

The configuration loader and validator are ready for integration into `core`, `maze`, and `entities`. You can import `ConfigLoader`, `GameConfig`, and `LevelConfig` directly without adding any extra validation or error handling on your side.

## Usage

```python
from pacman.config.loader import ConfigLoader, GameConfig, LevelConfig

loader = ConfigLoader()
config: GameConfig = loader.load_config("config.json")

# Accessing settings in core / maze:
lives: int = config.lives
first_level: LevelConfig = config.levels[0]
width, height = first_level.width, first_level.height
```

## Exposed Classes & Clamped Ranges

### `GameConfig`
* `lives: int` — clamped to `1..5` (default: `3`)
* `pacgum: int` — clamped to `0..10000` (default: `0`)
* `points_per_pacgum: int` — clamped to `1..100` (default: `10`)
* `points_per_super_pacgum: int` — clamped to `1..1000` (default: `50`)
* `points_per_ghost: int` — clamped to `1..1000` (default: `200`)
* `seed: int` — clamped to `0..4294967295` (default: `42`)
* `level_max_time: int` — clamped to `60..600` seconds (default: `90`)
* `highscore_filename: str` — validated plain filename (default: `"highscores.txt"`)
* `levels: list[LevelConfig]` — always contains **exactly 10** `LevelConfig` objects

### `LevelConfig`
* `width: int` — clamped to `15..33` (default progression: `15` up to `33`)
* `height: int` — clamped to `11..25` (default progression: `11` up to `25`)

## Guarantees & Integration Notes for `core` and `maze`

* **Zero-crash guarantee:** `load_config(path)` never raises exceptions; missing files, invalid JSON, or bad types automatically fall back to safe defaults with console warnings.
* **Fixed 10-level arc:** `len(config.levels)` is always `10` (short lists are padded with defaults, extra entries are trimmed). You can safely treat `config.levels[9]` (Level 10) as the final difficulty spike.
* **Even vs. odd maze dimensions:** Default dimensions are all odd (`15x11` to `33x25`), but custom configs can pass even numbers inside `[15..33]` and `[11..25]`. Make sure `MazeAdapter` handles or normalizes even dimensions if the external `A-Maze-ing` generator expects odd grid sizes.
* **Seed usage:** Use `config.seed` for Level 1 (with `PERFECT=False` for Pac-Man loops) and random seeds for Levels 2–10.
* **`pacgum == 0` convention:** Since `config.pacgum` defaults to `0`, treat `0` as "populate all standard corridor cells with pacgums" and any positive value (`> 0`) as the target/maximum pacgum count to place.