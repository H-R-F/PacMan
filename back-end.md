# Pac-Man Backend Guide (`core`, `maze`, `entities`)

This document explains every file, class, contract, and design decision in the Pac-Man backend packages:

- [`pacman/maze/`](pacman/maze/) — maze generation adapter and grid/wall model
- [`pacman/entities/`](pacman/entities/) — player, ghosts, pellets, and base actor class
- [`pacman/core/`](pacman/core/) — game controller, level timer, scoring, and planned cheats

The backend is intentionally **pure Python with zero `pygame` imports**. It owns all gameplay rules, movement timing, AI, collisions, timers, and state transitions, while the UI layer (`pacman/ui/`) handles input capture, rendering, menus, and screens.

---

## 1. File Overview

| File | Status | Exports / Contents | Responsibility |
| --- | --- | --- | --- |
| `pacman/maze/__init__.py` | Placeholder | Docstring only | Package marker (no re-exports yet) |
| `pacman/maze/grid.py` | Implemented | `UP`, `RIGHT`, `DOWN`, `LEFT`, `OPPOSITE`, `Grid` | 4-bit wall bitmask grid, bounds/walkability checks, symmetric movement validation |
| `pacman/maze/adapter.py` | Implemented | `MazeAdapter` | Adapter around external `mazegenerator.MazeGenerator`; builds validated `Grid` |
| `pacman/entities/__init__.py` | Placeholder | Docstring only | Package marker (no re-exports yet) |
| `pacman/entities/entity.py` | Implemented | `Entity` | Base class holding grid position `(x, y)` |
| `pacman/entities/player.py` | Implemented | `Player` | Input-buffered movement, life tracking, center respawn |
| `pacman/entities/ghost.py` | Implemented | `Ghost` | 4 ghost personalities, BFS chase pathfinding, reverse-BFS flee logic |
| `pacman/entities/pellet.py` | Implemented | `Pellet` | Regular and super pellets with `collected` flag |
| `pacman/core/__init__.py` | Placeholder | Docstring only | Package marker (no re-exports yet) |
| `pacman/core/scoring.py` | Implemented | `Scoring` | Monotonic (non-decreasing) score accumulator |
| `pacman/core/level.py` | Implemented | `Level` | Creates one level's maze via `MazeAdapter` and tracks level countdown timer |
| `pacman/core/cheats.py` | Stub | Docstring only | Planned reviewer/defense cheats (not yet implemented) |
| `pacman/core/game.py` | Implemented | `Game` | Single state owner & simulation controller called by the UI loop |

> Because the package `__init__.py` files do not re-export symbols yet, import directly from the concrete module paths (for example, `from pacman.core.game import Game`).

---

## 2. System Design & Architecture

### 2.1 Dependency Graph

```mermaid
flowchart TD
    UI["UI Layer (pac-man.py / pacman/ui/*)"]
    CFG["GameConfig / LevelConfig (pacman/config/loader.py)"]
    GAME["Game (pacman/core/game.py)"]
    LEVEL["Level (pacman/core/level.py)"]
    SCORING["Scoring (pacman/core/scoring.py)"]
    CHEATS["cheats.py (stub)"]
    ADAPTER["MazeAdapter (pacman/maze/adapter.py)"]
    EXT["External: mazegenerator.MazeGenerator"]
    GRID["Grid + Direction Constants (pacman/maze/grid.py)"]
    ENTITY["Entity (pacman/entities/entity.py)"]
    PLAYER["Player (pacman/entities/player.py)"]
    GHOST["Ghost (pacman/entities/ghost.py)"]
    PELLET["Pellet (pacman/entities/pellet.py)"]

    UI -->|"handle_input / toggle_pause / update"| GAME
    GAME -->|"get_state() dict snapshot"| UI
    CFG --> GAME
    GAME --> LEVEL
    GAME --> SCORING
    GAME --> PLAYER
    GAME --> GHOST
    GAME --> PELLET
    GAME --> GRID
    GAME -.->|"planned"| CHEATS
    LEVEL --> ADAPTER
    ADAPTER --> EXT
    ADAPTER --> GRID
    PLAYER --> ENTITY
    PLAYER --> GRID
    GHOST --> ENTITY
    GHOST --> PLAYER
    GHOST --> GRID
    PELLET --> ENTITY
```

### 2.2 Key Design Patterns & Decisions

1. **Single State Owner / Facade (`Game`)**
   All mutable game state (player, ghosts, pellets, level, score, timers, pause state, end flags) lives inside `Game`. The UI never modifies entities directly; it sends inputs and reads immutable-style snapshot dicts from `Game.get_state()`.
2. **Adapter Pattern (`MazeAdapter`)**
   Isolates the external `mazegenerator` package so changing or failing generator code cannot leak into gameplay or entity classes.
3. **4-Bit Wall Bitmask Grid (`Grid`)**
   Every tile stores an integer in `0..15` whose bits indicate closed walls (`UP=1`, `RIGHT=2`, `DOWN=4`, `LEFT=8`). Checking movement verifies both the current tile's exit bit and the neighbor tile's opposite bit.
4. **Decoupled Real-Time Timing (`time.perf_counter()`)**
   Movement and mode durations use monotonic wall-clock intervals instead of frame counts, so gameplay speed stays consistent regardless of rendering FPS:
   - Player step interval: `0.15s` (~6.67 tiles/sec)
   - Ghost step interval: `0.20s` (5.0 tiles/sec — slightly slower than player)
   - Super-pellet edible duration: `10s`
   - Eaten ghost respawn cooldown: `5s`
   - Level time limit: `config.level_max_time` seconds
   - Pause shifts `level.start_time`, `edible_start_time`, and each `ghost.eaten_time` forward by the paused duration so timers freeze accurately.
5. **Input Buffering (`Player.next_direction`)**
   Pressing a turn key stores the player's intent immediately; on each movement tick, `Player` switches to `next_direction` as soon as the turn is walkable, preventing missed corners.
6. **BFS AI & Reverse-BFS Fleeing (`Ghost`)**
   - Normal/chase mode runs Breadth-First Search from the ghost to a personality-specific target tile and steps to `path[0]`.
   - Edible mode computes a BFS distance map outward from the player and picks the adjacent reachable tile with the largest distance from the player.
7. **Anti-Tunneling Collision Check (`Game.check_ghost_collisions`)**
   Detects both same-tile overlap and head-on tile swaps (when player and ghost cross paths between two adjacent tiles in the same tick).
8. **Plain-Dict Snapshot DTO (`Game.get_state()`)**
   Returns plain Python `dict` / `list` / `tuple` / primitive values so the UI layer can render cleanly without coupling to backend object internals.

### 2.3 Coordinate & Direction Conventions (Important for UI)

- **Origin:** `(0, 0)` is the **top-left** tile.
- **Axes:** `x` increases right (`0 .. width - 1`); `y` increases down (`0 .. height - 1`).
- **Grid indexing:** row-major `maze[y][x]` (`height = len(maze)`, `width = len(maze[0])`).
- **Direction bitmask constants** (defined in `pacman/maze/grid.py`):

| Constant | Value | Binary | Delta `(dx, dy)` | Opposite |
| --- | --- | --- | --- | --- |
| `UP` | `1` | `0b0001` | `(0, -1)` | `DOWN` (`4`) |
| `RIGHT` | `2` | `0b0010` | `(+1, 0)` | `LEFT` (`8`) |
| `DOWN` | `4` | `0b0100` | `(0, +1)` | `UP` (`1`) |
| `LEFT` | `8` | `0b1000` | `(-1, 0)` | `RIGHT` (`2`) |
| *(idle)* | `0` | `0b0000` | `(0, 0)` | — |

- **Wall semantics:**
  - `cell & direction != 0` → wall present (blocked).
  - `cell & direction == 0` → open passage (no wall on this tile's side).
  - `cell == 15` (`0b1111`) → all four sides walled; `Grid.is_walkable()` returns `False`.

---

## 3. Package-by-Package Explanation

### 3.1 `pacman/maze/`

#### `pacman/maze/__init__.py`
Docstring-only package marker describing the maze package's responsibility.

#### `pacman/maze/grid.py`
Defines the direction bitmask constants (`UP`, `RIGHT`, `DOWN`, `LEFT`), the `OPPOSITE` mapping, and the `Grid` class.

- **`Grid(maze: list[list[int]])`**
  Validates the 2D matrix on construction and raises `ValueError` if:
  - `maze` is empty or the first row is empty.
  - Rows have inconsistent lengths (not rectangular).
  - Any cell is not strictly an `int` (`type(cell) is not int`, rejecting `bool`) or is outside `0..15`.
  Stores the validated matrix on `self.maze`.
- **`is_walkable(x: int, y: int) -> bool`**
  Returns `False` if `(x, y)` is out of bounds or `self.maze[y][x] == 15`; otherwise `True`.
- **`can_move(x: int, y: int, direction: int) -> bool`**
  Performs a full symmetric wall check:
  1. Current cell `(x, y)` must be walkable.
  2. `direction` must be one of `UP`, `RIGHT`, `DOWN`, `LEFT` (otherwise returns `False`, so `direction == 0` is safely rejected).
  3. Current cell must not have the `direction` wall bit set (`self.maze[y][x] & direction`).
  4. Destination cell `(next_x, next_y)` must be walkable (also performs bounds check).
  5. Destination cell must not have the `OPPOSITE[direction]` wall bit set.

#### `pacman/maze/adapter.py`
Contains `MazeAdapter`, the boundary wrapping external `mazegenerator.MazeGenerator`.

- **`MazeAdapter(size=(15, 15), perfect=False, seed=0)`**
  1. Calls `MazeGenerator(size=size, perfect=perfect, seed=seed)`. Wraps any exception in `RuntimeError`.
  2. Wraps `self.generator.maze` in `Grid(...)`. Converts `ValueError`, `TypeError`, `AttributeError` into `RuntimeError`.
  3. Copies metadata attributes from the generator: `self.entry`, `self.exit`, `self.shortest_path`. Converts missing attributes into `RuntimeError`.

> Note: `MazeAdapter` raises `RuntimeError` on failure instead of returning a fallback maze. Top-level callers (such as `pac-man.py`) should catch `RuntimeError` and `ValueError` cleanly to prevent user-facing tracebacks.

---

### 3.2 `pacman/entities/`

#### `pacman/entities/__init__.py`
Docstring-only package marker.

#### `pacman/entities/entity.py`
Defines the minimal base class `Entity`:
- Attributes: `self.x: int`, `self.y: int`.
- Inherited by `Player`, `Ghost`, and `Pellet` so all grid actors share coordinate attributes.

#### `pacman/entities/player.py`
Defines `Player(Entity)` with input buffering, wall-checked movement, lives, and respawn.

- **Attributes:**
  - `x`, `y` (from `Entity`) — current grid position
  - `start_x`, `start_y` — spawn coordinates captured at construction (used by `respawn()`)
  - `grid: Grid` — reference used for `can_move` queries
  - `direction: int` — current active movement/facing direction (`0` when stationary)
  - `next_direction: int` — buffered turn direction from latest input
  - `lives: int` — remaining lives (defaults to `3`)
- **Methods:**
  - `set_direction(direction: int) -> None` — stores `direction` in `self.next_direction`.
  - `update_position() -> None` — if `grid.can_move(x, y, next_direction)`, promotes `next_direction` to `direction`. Then, if `grid.can_move(x, y, direction)`, advances `(x, y)` by 1 tile in `direction`. (Note: compares `direction` against literals `1`, `2`, `4`, `8`, matching `UP`, `RIGHT`, `DOWN`, `LEFT`.)
  - `lose_life() -> None` — decrements `self.lives` by `1` while `self.lives > 0`.
  - `respawn() -> None` — resets `(x, y)` to `(start_x, start_y)` and clears both `direction` and `next_direction` to `0`.

#### `pacman/entities/ghost.py`
Defines `Ghost(Entity)` with autonomous BFS navigation, 4 corner-keyed personalities, and edible flee behavior.

- **Attributes:**
  - `id: str` — one of `'top_left'`, `'top_right'`, `'bottom_left'`, `'bottom_right'` (determines AI personality and typically ghost color in the UI)
  - `x`, `y` — current tile
  - `start_x`, `start_y` — home corner spawn tile
  - `grid: Grid` — maze reference
  - `direction: int` — current facing direction (`UP`, `RIGHT`, `DOWN`, `LEFT`)
  - `player: Player` — reference read for player position and direction
  - `is_edible: bool` — `True` while vulnerable after a super pellet (initially `False`)
  - `is_eaten: bool` — `True` while waiting to respawn after being eaten (initially `False`)
  - `eaten_time: float | None` — `time.perf_counter()` timestamp when eaten (used by `Game` for the `5s` cooldown)
- **Ghost Personalities (`get_target()`):**
  Uses Manhattan distance `dist = |x - player.x| + |y - player.y|` and the player's facing offset (`dx, dy`):

  | Ghost `id` | Behavior | Target Tile |
  | --- | --- | --- |
  | `'top_left'` | Direct chaser | Player's current tile |
  | `'top_right'` | Ambusher | `4` tiles **ahead** of player if `dist > 4`, else player tile |
  | `'bottom_left'` | Rear follower | `4` tiles **behind** player if `dist > 4`, else player tile |
  | `'bottom_right'` | Shy / scatter | Own `(start_x, start_y)` if `dist <= 6`, else player tile |

  If the computed target is not walkable or equals the ghost's own position, `get_target()` falls back to the player's current tile.

- **Methods:**
  - `find_path() -> list[tuple[int, int]]` — BFS from `(self.x, self.y)` to `get_target()` using `grid.can_move`; returns the path excluding the starting tile (or `[]` if unreachable).
  - `get_next_position() -> tuple[int, int] | None` — returns `path[0]` from `find_path()`, or `None` if empty.
  - `find_distances() -> dict[tuple[int, int], int]` — BFS flood-fill starting from the player's tile, mapping every reachable tile to its shortest step distance from the player.
  - `flee() -> tuple[int, int] | None` — checks reachable neighbors of `(self.x, self.y)` present in `find_distances()` and returns the one maximizing distance from the player.
  - `move() -> None`:
    - Returns immediately if `self.is_eaten`.
    - Chooses `self.flee()` if `self.is_edible`, otherwise `self.get_next_position()`.
    - Updates `self.direction` from the `(old -> new)` delta and moves `(self.x, self.y)` to `next_position`.

#### `pacman/entities/pellet.py`
Defines `Pellet(Entity)`:
- Attributes:
  - `x`, `y` (from `Entity`) — grid coordinates
  - `is_super: bool` — `False` for regular Pac-Dot, `True` for corner Power Pellet
  - `collected: bool` — starts `False`; set to `True` when eaten by the player

---

### 3.3 `pacman/core/`

#### `pacman/core/__init__.py`
Docstring-only package marker.

#### `pacman/core/scoring.py`
Defines `Scoring`:
- `self.score: int = 0`
- `add_point(points: int) -> None` — adds `points` only when `points > 0`, guaranteeing score can never decrease.

#### `pacman/core/level.py`
Defines `Level`, connecting a level number, dimensions, seed, and countdown timer to `MazeAdapter`.

- **Constructor:** `Level(level_number: int, size: tuple[int, int], seed: int, time_limit: int)`
  - Creates `MazeAdapter(size=size, perfect=False, seed=seed)` (`perfect=False` guarantees looping corridors as required by Pac-Man).
  - Exposes `maze_adapter`, `grid`, `entry`, `exit`, `shortest_path`, `level_number`, `time_limit`, and `start_time = time.perf_counter()`.
- **Method:** `is_time_up() -> bool`
  - Returns `time.perf_counter() - self.start_time >= self.time_limit`.

#### `pacman/core/cheats.py`
Currently a **docstring-only stub**. Lists the intended defense/reviewer cheats: invincibility, level skip, ghost freeze, extra lives, and speed boost. Not yet imported or used by `Game`.

#### `pacman/core/game.py`
Defines `Game`, the main controller and simulation engine.

##### Initialization (`__init__(config: GameConfig)`)
- Stores `config`, sets `current_level = 0`, creates `Scoring()`.
- Sets flags: `game_over = False`, `level_completed = False`, `game_won = False`, `pause_start = None`.
- Sets intervals: `player_move_interval = 0.15`, `ghost_move_interval = 0.20`.
- Copies `remaining_lives = config.lives` (persisted across levels).
- Calls `self.setup_level()` immediately to build Level 1.

##### Level Setup (`setup_level()`)
1. Reads `width` and `height` from `config.levels[current_level]`.
2. Uses fixed `config.seed` for level 1 (`current_level == 0`), and `random.SystemRandom().randint(1, 2147483647)` for all later levels.
3. Builds `Level(...)` and binds `self.grid = self.level.grid`.
4. Initializes `player_last_move_time` and `ghost_last_move_time` to `time.perf_counter()`.
5. Uses BFS (`get_start`) from `(width // 2, height // 2)` to find the nearest walkable player spawn and creates `Player(..., direction=0, lives=self.remaining_lives)`.
6. Uses BFS (`get_start`) from the 4 maze corners (`(0,0)`, `(width-1,0)`, `(0,height-1)`, `(width-1,height-1)`) for `'top_left'`, `'top_right'`, `'bottom_left'`, `'bottom_right'`. Validates that all 4 ghost spawns exist, are unique, and do not overlap the player spawn (raises `ValueError` otherwise).
7. Creates 4 `Ghost` objects, each given a random valid initial direction via `set_direction_ghost(start)`.
8. Populates `self.pellets`:
   - Regular pellets (`is_super=False`) on every walkable tile that has at least one valid move (`can_move`), excluding the player spawn and the 4 ghost spawns.
   - Super pellets (`is_super=True`) on each of the 4 ghost starting positions.
9. Resets `edible_start_time = None` and `level_completed = False`.

##### Per-Tick Simulation Flow (`update()`)

```mermaid
flowchart TD
    START["update()"] --> ENDCHK{"game_over or paused?"}
    ENDCHK -->|Yes| RET["return"]
    ENDCHK -->|No| LVLCHK{"level_completed?"}
    LVLCHK -->|Yes| NEXT["next_level() -> return"]
    LVLCHK -->|No| TIMECHK{"level.is_time_up()?"}
    TIMECHK -->|Yes| GO["game_over = True -> return"]
    TIMECHK -->|No| MODES["update_ghost_mode() + update_eaten_ghosts()"]
    MODES --> TIMERS["Check player_can_move & ghosts_can_move"]
    TIMERS --> SNAP["Save player_old_position & ghost_old_positions"]
    SNAP --> MOVE["Move player (if due) & ghosts (if due)"]
    MOVE --> PEL["collect_pellets() (if player moved)"]
    PEL --> COL["check_ghost_collisions(old_player, old_ghosts)"]
    COL --> GOCHK{"game_over?"}
    GOCHK -->|Yes| RET2["return"]
    GOCHK -->|No| DONE{"is_level_completed()?"}
    DONE -->|Yes| FLAG["level_completed = True"]
    DONE -->|No| RET3["return"]
```

##### Method Reference
| Method | Behavior |
| --- | --- |
| `toggle_pause() -> None` | First call records `pause_start = now`. Second call adds paused elapsed time to `level.start_time`, `edible_start_time` (if active), and each `ghost.eaten_time` (if set), then resets `pause_start = None`. |
| `handle_input(direction: int) -> None` | Ignored if `game_over` or paused; otherwise calls `self.player.set_direction(direction)`. |
| `update() -> None` | Advances one simulation tick (see flowchart above). |
| `next_level() -> None` | If `current_level + 1 >= len(config.levels)`, sets `game_won = True` and `game_over = True`. Otherwise increments `current_level` and calls `setup_level()` (preserving `scoring` and `remaining_lives`). |
| `collect_pellets() -> None` | Checks uncollected pellets matching player tile. Regular pellet adds `config.points_per_pacgum`. Super pellet adds `config.points_per_super_pacgum`, resets `edible_start_time = now`, and marks all non-eaten ghosts `is_edible = True`. |
| `update_ghost_mode() -> None` | If `edible_start_time` has elapsed `>= 10s`, sets `is_edible = False` on non-eaten ghosts and clears `edible_start_time`. |
| `update_eaten_ghosts() -> None` | After `>= 5s` since `ghost.eaten_time`, clears `is_eaten`, moves ghost back to `(start_x, start_y)`, picks a new random valid direction, sets `is_edible = (self.edible_start_time is not None)`, and clears `eaten_time`. |
| `check_ghost_collisions(player_old, ghosts_old) -> None` | Checks same-tile and tile-swap collisions. Skips eaten ghosts. Edible ghost → marks `is_eaten = True`, `is_edible = False`, sets `eaten_time`, awards `config.points_per_ghost`. Normal ghost → calls `player.lose_life()`, syncs `remaining_lives`. If lives remain, respawns player, resets all ghosts to start corners, clears `edible_start_time`, and breaks. Otherwise sets `game_over = True` and breaks. |
| `get_start(cell) -> tuple[int, int] \| None` | BFS outward from `cell` (right, down, left, up) returning the first walkable tile, or `None`. |
| `set_direction_ghost(cell) -> int` | Picks a random valid direction from `cell` via `grid.can_move`; raises `ValueError` if trapped. |
| `can_player_move() -> bool` / `can_ghost_move() -> bool` | Interval gates using `time.perf_counter()`. When returning `True`, they update the corresponding `*_last_move_time`. |
| `is_level_completed() -> bool` | Returns `True` when every pellet in `self.pellets` has `collected == True`. |
| `get_state() -> dict` | Returns the snapshot dictionary consumed by the UI (schema below). |

##### `Game.get_state()` Schema

```python
{
    "maze": list[list[int]],           # 2D matrix maze[y][x], values 0..15 (wall bitmask)
    "player": {
        "position": (int, int),        # (x, y) tile coordinates
        "direction": int,              # 0 (idle), 1 (UP), 2 (RIGHT), 4 (DOWN), 8 (LEFT)
        "lives": int,                  # remaining lives
    },
    "ghosts": [                        # 4 dicts
        {
            "id": str,                 # 'top_left' | 'top_right' | 'bottom_left' | 'bottom_right'
            "position": (int, int),    # (x, y) tile coordinates
            "direction": int,          # 1 (UP), 2 (RIGHT), 4 (DOWN), 8 (LEFT)
            "is_edible": bool,         # True while frightened / edible
            "is_eaten": bool,          # True while respawning (hide or show eyes/ghost house)
        },
    ],
    "pellets": [
        {
            "position": (int, int),    # (x, y) tile coordinates
            "is_super": bool,          # True for Power Pellet, False for Pac-Dot
            "collected": bool,         # skip drawing when True
        },
    ],
    "remaining_time": int,             # seconds left, clamped to >= 0 (frozen when paused)
    "paused": bool,                    # True while paused
    "score": int,                      # cumulative non-decreasing score
    "level": int,                      # 1-indexed level number (current_level + 1)
    "game_won": bool,                  # True when all configured levels are cleared
    "game_over": bool,                 # True on loss OR final victory (check game_won!)
    "level_completed": bool,           # True for 1 tick before next_level() runs
}
```

> **Important for UI:** Both losing and winning set `state["game_over"] == True`. Always check `state["game_won"]` to decide whether to show Victory (`is_victory=True`) or Game Over (`is_victory=False`) in `EndScreen.show_end_screen(state["score"], state["game_won"])`.

---

## 4. Working With the Backend (UI Integration Guide)

### 4.1 Minimal Game Loop Skeleton

```python
import pygame

from pacman.config.loader import ConfigLoader
from pacman.core.game import Game
from pacman.maze.grid import DOWN, LEFT, RIGHT, UP

KEY_TO_DIR = {
    pygame.K_UP: UP,
    pygame.K_w: UP,
    pygame.K_RIGHT: RIGHT,
    pygame.K_d: RIGHT,
    pygame.K_DOWN: DOWN,
    pygame.K_s: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_a: LEFT,
}

config = ConfigLoader().load_config("config.json")
game = Game(config)

# Inside the Pygame loop:
for event in pygame.event.get():
    if event.type == pygame.KEYDOWN:
        if event.key in KEY_TO_DIR:
            game.handle_input(KEY_TO_DIR[event.key])
        elif event.key in (pygame.K_p, pygame.K_ESCAPE):
            game.toggle_pause()

game.update()
state = game.get_state()

if state["game_over"]:
    is_victory = state["game_won"]
    final_score = state["score"]
    # Hand off to EndScreen(screen, clock, highscore_manager).show_end_screen(final_score, is_victory)
```

### 4.2 Rendering Walls from `state["maze"]`

For each tile `(x, y)` with `cell = state["maze"][y][x]` and pixel top-left `(px, py)` of size `tile`:

- If `cell == 15`: fill the entire tile as a solid wall block.
- Otherwise:
  - `if cell & UP:` draw top wall segment `(px, py) -> (px + tile, py)`
  - `if cell & RIGHT:` draw right wall segment `(px + tile, py) -> (px + tile, py + tile)`
  - `if cell & DOWN:` draw bottom wall segment `(px, py + tile) -> (px + tile, py + tile)`
  - `if cell & LEFT:` draw left wall segment `(px, py) -> (px, py + tile)`

---

## 5. Known Gaps & Implementation Notes

Things to be aware of when integrating or extending the backend:

1. **`cheats.py` is unimplemented.** Cheat toggles are still a docstring stub and are not connected to `Game`.
2. **`config.pacgum` is currently unused.** `Game.setup_level()` places normal pellets on every walkable connected cell (except player and ghost starts) instead of capping/sampling to `config.pacgum`.
3. **Timer expiration ends the whole game.** When `level.is_time_up()` is `True`, `Game.update()` sets `self.game_over = True` immediately (it does not deduct one life and reset the level, even though `level.py`'s docstring mentions that as an option).
4. **No built-in fallback maze in `MazeAdapter`.** If `mazegenerator` fails, `MazeAdapter` raises `RuntimeError`; catch `RuntimeError` and `ValueError` at startup and around level transitions.
5. **Post-pause movement burst.** `toggle_pause()` adjusts `level.start_time`, `edible_start_time`, and `ghost.eaten_time`, but not `player_last_move_time` or `ghost_last_move_time`. After unpausing from a pause longer than `0.20s`, both player and ghosts can move immediately on the first resumed tick.
6. **One-tick level transition.** When the last pellet is eaten, `update()` sets `level_completed = True` and returns; `next_level()` runs on the subsequent `update()` call.
7. **Stationary direction `0`.** `Player.direction` is `0` at level start and immediately after `respawn()`. Ensure the renderer draws a default Pac-Man orientation when `direction == 0`.
8. **Unused metadata.** `Level` copies `entry`, `exit`, and `shortest_path` from `MazeAdapter`, though `Game` does not currently read them (handy if you want visual indicators or debugging overlays).
9. **Eaten ghosts inherit active edible state.** If a ghost finishes its `5s` respawn while a super pellet's `10s` timer is still running, `update_eaten_ghosts()` sets `ghost.is_edible = True` automatically. Eating another super pellet resets `edible_start_time` to now.
10. **Naming & style mismatches to track for `flake8`/`mypy`:**
    - `pacman/core/scoring.py` defines `Scoring` (referred to as `Scorer` in `management/class_management.md`).
    - `Game.get_state()` is annotated `-> dict` rather than `-> dict[str, Any]`.
    - `pacman/entities/player.py` compares `self.direction` to literal `1, 2, 4, 8` rather than importing `UP, RIGHT, DOWN, LEFT`.
    - `pacman/core/game.py` has a minor typo in an error string (`"Invalide or duplicate ghost starting position"`).
