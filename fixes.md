# Pac-Man — Issues & Fix Plan by Owner (`pac_man_issues_solutions_guide.md`)

> **Status:** All previous automated code edits were reverted, so none of the fixes below are currently applied in the codebase. Use this document to split the work cleanly between **Backend (Teammate — P1)** and **UI & Integration (You — P2)**.

---

## Quick Ownership Summary

| Owner | Scope | Issues |
| --- | --- | --- |
| **Backend (Teammate — P1)** | `pacman/core/`, `pacman/maze/`, `pacman/entities/` | **1.1**, **1.3**, **1.6**, **1.7**, **1.9** (+ backend side of **1.2**, **1.4**, **1.5**, **1.8**) |
| **UI & Integration (You — P2)** | `pacman/ui/`, `pac-man.py` | **2.1–2.8**, **3.1–3.6** (+ UI error banner for **1.8**) |
| **Shared Decisions (P1 + P2)** | Gameplay rules & contracts | **1.2**, **1.4**, **1.5**, **1.8**, **1.9** (`Scoring` name) |

---

## 1. Backend Problems — Teammate (P1)

### To Fix

#### [1.1] Game Speed, Edible Ghost Slowdown & Start/Respawn Freeze *(High)*
- **File:** `pacman/core/game.py` (optional: `pacman/entities/ghost.py`)
- **Problem:** Movement uses real-time intervals (`0.15s` player, `0.20s` ghosts) so lowering Pygame FPS does not slow the game down. All 4 ghosts chase immediately from frame `0` with exact shortest-path BFS, edible ghosts still move at full speed, and there is no grace period on spawn/respawn.
- **Suggested fix:**
  - Change `self.player_move_interval` from `0.15` to `0.19` (range `0.18–0.22s`).
  - Change `self.ghost_move_interval` from `0.20` to `0.35` (range `0.32–0.40s`).
  - Add `self.edible_ghost_move_interval = 0.45` and use it in `can_ghost_move()` whenever `self.edible_start_time is not None`.
  - Add `self.ghost_freeze_duration = 1.8` and `self.ghost_freeze_until`: set `now + self.ghost_freeze_duration` in `setup_level()` and after player respawn in `check_ghost_collisions()`, and return `False` in `can_ghost_move()` while `current_time < self.ghost_freeze_until`.
  - *(Optional AI tweak)* Add a small random turn chance or staggered ghost release in `pacman/entities/ghost.py` if chasing still feels too aggressive.
- **Why:** Makes corners readable, rewards eating Power Pellets, and gives the player time to orient after spawn/respawn.

#### [1.3] Post-Pause Movement Burst *(Medium)*
- **File:** `pacman/core/game.py` (`toggle_pause`)
- **Problem:** On resume, `toggle_pause()` shifts `level.start_time`, `edible_start_time`, and each `ghost.eaten_time` forward, but does **not** shift `player_last_move_time` or `ghost_last_move_time` (or `ghost_freeze_until` once added).
- **Suggested fix:** On resume, also add `paused` to:
  - `self.player_last_move_time`
  - `self.ghost_last_move_time`
  - `self.ghost_freeze_until` (once **1.1** is added)
- **Why:** Prevents both player and ghosts from stepping instantly on the first frame after any pause longer than `0.20s`.

#### [1.9] Unimplemented Cheats & Minor Backend Cleanups *(Low–Medium)*
- **Files:** `pacman/core/cheats.py`, `pacman/core/game.py`, `pacman/entities/player.py`, `pacman/core/scoring.py`
- **Problems & suggested fixes:**
  - `pacman/core/cheats.py` is still a docstring-only stub (implement invincibility, level skip, ghost freeze, extra lives, speed boost if required for defense).
  - `pacman/core/game.py`: add `from typing import Any`, change `get_state(self) -> dict` to `get_state(self) -> dict[str, Any]`, and fix typo `"Invalide"` → `"Invalid"` in the duplicate-corner `ValueError` message.
  - `pacman/entities/player.py`: import `DOWN, LEFT, RIGHT, UP` from `pacman.maze.grid` and replace raw literals `1, 2, 4, 8` in `update_position()`.
  - `pacman/core/scoring.py`: class is named `Scoring` while `management/class_management.md` calls it `Scorer` (confirm with P2 before renaming so imports don't break).
- **Why:** Needed for clean `flake8` / `mypy` compliance and defense readiness without altering gameplay logic.

### Keep / Verify (Backend Behavior)

#### [1.6] Overwritten Turn Buffer *(Low — Optional)*
- **File:** `pacman/entities/player.py` (`set_direction`)
- **Problem:** Pressing two direction keys before the next movement tick overwrites `Player.next_direction`.
- **Suggested action:** Acceptable for simple arcade feel; only replace with a small input queue if tighter cornering is wanted.

#### [1.7] Head-On Tile Swaps Count as Collisions *(Low — No Change Needed)*
- **File:** `pacman/core/game.py` (`check_ghost_collisions`)
- **Problem:** Crossing paths with a ghost between adjacent tiles triggers a collision.
- **Suggested action:** Keep the anti-tunneling check; slowing down the intervals in **1.1** makes swaps easy to anticipate and avoid.

---

## 2. UI & Integration Problems — You (P2)

### A. Critical Integration & Crashes (`pac-man.py`, `pacman/ui/screens.py`, `pacman/ui/menu.py`, `pacman/ui/assets.py`)

#### [3.1] Unwired `PauseScreen` Causes `NameError` *(Critical)*
- **Files:** `pacman/ui/screens.py`, `pac-man.py`
- **Problem:** Pressing `P` or `ESC` in `PacManApp.run_game()` calls `show_pause_screen(self.screen, self.clock)`, which does not exist or is not imported.
- **Suggested fix:**
  - Add `class PauseScreen` in `pacman/ui/screens.py` matching the panel style and yellow triangle cursor of `MainMenu` and `EndScreen`.
  - Options: `["Resume", "Main Menu", "Exit"]`, returning `"Resume"`, `"Menu"`, or `"Exit"`. Support `UP`/`DOWN`, `ENTER`/`KP_ENTER`, `P`/`ESC` (resume), and window close (`"Exit"`).
  - Import and instantiate `self.pause_screen = PauseScreen(self.screen, self.clock)` in `PacManApp.__init__()`, call `self.pause_screen.show_pause_screen()` in `run_game()`, and call `game.toggle_pause()` a second time **only** when `"Resume"` is returned.
- **Why:** Fixes the crash on pause and prevents aborted runs from entering `EndScreen`.

#### [3.2] Unwired `EndScreen` Causes `NameError` *(Critical)*
- **File:** `pac-man.py`
- **Problem:** When `state["game_over"]` is `True`, `run_game()` calls undefined `show_end_screen(...)` instead of the OOP `EndScreen` class.
- **Suggested fix:** Import and instantiate `self.end_screen = EndScreen(self.screen, self.clock, self.highscore_manager)` in `PacManApp.__init__()`, and call `self.end_screen.show_end_screen(state["score"], state["game_won"])`.
- **Why:** Fixes the end-of-game crash and routes both Loss (`game_won=False`) and Victory (`game_won=True`) correctly since the backend sets `game_over = True` for both.

#### [3.3] `"Play"` vs `"Play Again"` Return String Mismatch *(High)*
- **File:** `pacman/ui/screens.py` (`EndScreen.show_end_screen`)
- **Problem:** Selecting `"Play Again"` (index `0`) currently returns `"Play"`, while `PacManApp.run()` checks `elif state == "Start Game" or state == "Play Again":`. Returning `"Play"` falls into `else: state = "Exit"` and closes the entire app.
- **Suggested fix:** Change `return "Play"` to `return "Play Again"`.
- **Standardized return contract across UI:** `"Menu"`, `"Start Game"`, `"Play Again"`, `"View Highscores"`, `"Resume"`, `"Exit"`.

#### [1.8 (UI side)] On-Screen Error Banner on Maze Load Failure *(Medium)*
- **File:** `pac-man.py` (`PacManApp.show_error`, `PacManApp.run_game`)
- **Problem:** When `Game(config)` or `game.update()` raises `(RuntimeError, ValueError)`, the app only prints to the terminal and silently returns to `"Menu"`.
- **Suggested fix:** Add a small `show_error(message)` screen in `PacManApp` showing the error with `ENTER` / `KP_ENTER` / `SPACE` / `ESC` returning `"Menu"` (and `QUIT` returning `"Exit"`).
- **Why:** Surfaces generation/spawn failures cleanly in the GUI without crashing.

#### [3.4] Relative Asset & Config Paths *(Medium)*
- **Files:** `pacman/ui/assets.py`, `pac-man.py`
- **Problem:** `"config.json"`, `"pacman/highscores.txt"`, fonts, backgrounds, and sprite paths assume the game is launched from the project root.
- **Suggested fix:**
  - In `pacman/ui/assets.py`, resolve asset paths from `PACMAN_DIR = Path(__file__).resolve().parent.parent`.
  - In `pac-man.py`, resolve `config.json` and `pacman/highscores.txt` from `PROJECT_ROOT = Path(__file__).resolve().parent`.
- **Why:** Allows running the app from any working directory without `FileNotFoundError`.

#### [3.5] Wildcard Imports & Linter Warnings *(Low–Medium)*
- **Files:** `pacman/ui/menu.py`, `pacman/ui/screens.py` (plus `pacman/ui/renderer.py` duplicate docstring)
- **Problem:** `from pacman.ui.assets import *` causes `flake8` `F403`/`F405` warnings and prevents strict `mypy` checking.
- **Suggested fix:** Replace `import *` with explicit named imports of the symbols used in each file.
- **Environment check already done:** Both `.venv/bin/python` and `python3` resolve `pacman` to `/home/ayoub/PacMan/pacman` (no stale `site-packages` copy in this environment).

#### [3.6] Numpad Enter Ignored *(Low)*
- **Files:** `pacman/ui/menu.py`, `pacman/ui/screens.py` (`PauseScreen`), `pacman/ui/renderer.py` (`show_level_completed`), `pac-man.py` (`show_error`)
- **Problem:** `MainMenu.show_main_menu()` only checks `pygame.K_RETURN`.
- **Suggested fix:** Check `event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)` across menus and confirmation overlays (`EndScreen` already handles both).

---

### B. Rendering & Animation (`pacman/ui/renderer.py`)

#### [2.1] Ghost Flashing / Twitching & Opaque JPEG Backgrounds *(High)*
- **Problem:**
  1. `draw_ghosts()` adds a `2px` vertical bounce (`offset_anim_y`) 6 times per second.
  2. All 7 entity sprites in `pacman/assets/entities/` are **opaque `2048×2048` `.jpg` images** (no alpha channel, with JPEG compression noise around the black background). Calling `.convert_alpha()` keeps the black square opaque, clipping cyan walls and pellets.
- **Suggested fix:**
  - Remove `offset_anim_y` in `draw_ghosts()`.
  - Load raw JPEGs with `.convert()` instead of `.convert_alpha()`.
  - In `prepare_sprites()`, convert each scaled sprite to RGBA and clear outer near-black pixels (`r, g, b <= 24`) via a corner-seeded BFS flood-fill (`_remove_background`). This removes the black box and Pac-Man's mouth wedge while preserving the dark navy pupils (`rgb ~ (24–28, 25–27, 45–47)`).
  - Keep exactly one `pygame.display.update()` and one `self.clock.tick(60)` per game loop iteration (already true in `pac-man.py`).

#### [2.2] Pac-Man Chews While Standing Still *(Medium)*
- **Problem:** `anim_timer` keeps toggling open/closed mouth frames even when `player["direction"] == 0`.
- **Suggested fix:** Keep `player_open` static when `direction == 0`, and only toggle mouth frames when `direction != 0`.

#### [2.3] Off-Center Pac-Man Wobble *(Verified — No Change Needed)*
- **Finding:** Both `pacman_open.jpg` and `pacman_closed.jpg` are already strictly square (`2048×2048`, `1:1`) with the yellow circle centered identically at `(1024, 1024)` (`closed` bbox `(412, 412, 1636, 1636)`, `open` bbox `(412, 412, 1548, 1636)`). No image edits needed.

#### [2.4] Repeated Per-Frame Rotations *(Low–Medium)*
- **Problem:** `draw_player()` calls `pygame.transform.rotate()` / `flip()` every frame at 60 FPS.
- **Suggested fix:** Pre-compute `player_open_frames` and `player_closed_frames` dictionaries for `RIGHT`, `LEFT`, `UP`, `DOWN` once inside `prepare_sprites()`, and look up `frames.get(direction, frames[RIGHT])` in `draw_player()`.

#### [2.5] Cramped Details on Larger Mazes *(Low–Medium)*
- **Problem:** Fixed `2px` wall lines look thick on the `33×25` maze (`tile_size = 28` in the `1440×810` window).
- **Suggested fix:** Use `wall_width = max(1, min(2, tile_size // 20))` in `draw_maze()` (`2px` on `15×11` / `21×15`, `1px` on `33×25`).

#### [2.6] Potential HUD Text Overlap *(Low)*
- **Problem:** `LEVEL` and `TIME` use fixed offsets (`WIDTH // 2 - 110` and `WIDTH // 2 + 110`).
- **Suggested fix:** Use proportional spacing in `draw_hud()`, e.g., `int(WIDTH * 0.40)` for `LEVEL` and `int(WIDTH * 0.62)` for `TIME` (at `1440px`: `40`, `576`, `892`, `1400`).

#### [2.7] No Clear Respawn Cue for Eaten Ghosts *(Low)*
- **Problem:** Eaten ghosts draw only two tiny `3px` white circles during the `5s` respawn window.
- **Suggested fix:** Draw scaled white eyes (`eye_offset = max(3, tile_size // 6)`, `eye_radius = max(3, tile_size // 7)`) with dark navy pupils `(26, 26, 46)` shifted slightly in `ghost["direction"]`.

#### [2.8] Un-Skippable Level-Clear Banner *(Low)*
- **Problem:** `show_level_completed()` locks gameplay for `120` frames (`2s`) and only listens for `pygame.QUIT`.
- **Suggested fix:** Return `"Continue"` early on `K_RETURN`, `K_KP_ENTER`, or `K_SPACE`, and update the hint text to mention skipping.

---

## 3. Shared Decisions — Discuss Together (P1 + P2)

| Issue | Question to Agree On | Current State |
| --- | --- | --- |
| **1.2 Timer Expiration** | Should `level.is_time_up()` end the whole game immediately, or deduct one life and reset the level if lives remain? | Sets `game_over = True` immediately in `pacman/core/game.py`. |
| **1.4 Super Pellets on Ghost Corners** | Keep them on the 4 ghost starting corners (high-risk/high-reward), or move them to nearby open corridor tiles? | Placed directly on the 4 ghost starting positions in `Game.setup_level()`. |
| **1.5 `config.pacgum` Unused** | Remove `"pacgum"` from `config.json`/`loader.py`, or make `Game.setup_level()` sample/limit regular pellets to it? | `config.json` currently sets `"pacgum": 0` — do **not** cap pellets to it without changing the config value, or levels will start empty and win immediately. |
| **1.8 Maze Generation Failure** | Keep `MazeAdapter` raising `RuntimeError` (and let `PacManApp.show_error()` display it), or add a fallback default maze in `MazeAdapter`? | Raises `RuntimeError`/`ValueError`; `pac-man.py` only prints to terminal. |
| **1.9 `Scoring` vs `Scorer`** | Keep class name `Scoring` (and update `management/class_management.md`), or rename it to `Scorer`? | Named `Scoring` in `pacman/core/scoring.py`. |
