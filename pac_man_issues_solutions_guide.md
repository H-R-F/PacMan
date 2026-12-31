# Pac-Man — Known Issues, Root Causes & Solutions

This document summarizes the gameplay, rendering, and integration problems identified while testing the Pac-Man game, explains **why** each issue occurs, and lists concrete **solutions** you and your teammate can apply.

---

## 1. Gameplay & Backend (`pacman/core/`, `maze/`, `entities/`)

### 1.1 Game Feels Too Fast & Ghosts Catch You Immediately
* **Why it happens:**
  * Movement uses real-time intervals (`time.perf_counter()`), so lowering Pygame FPS does **not** slow the game down.
  * `player_move_interval` is `0.15s` (~6.67 tiles/sec) and `ghost_move_interval` is `0.20s` (5.0 tiles/sec), causing fast full-tile jumps with very little reaction time at corners.
  * All 4 ghosts run exact shortest-path BFS from frame `0` with no scatter phase, random turn error, or staggered release.
  * The player spawns stationary (`direction = 0`) in the center while all 4 corners converge simultaneously, and there is no grace period after losing a life.
  * Edible ghosts still move at full speed (`0.20s` per tile) while fleeing via reverse-BFS.
* **Suggested solutions (in `pacman/core/game.py`):**
  * Slow down `player_move_interval` to `0.18–0.22s` and widen `ghost_move_interval` to `0.32–0.40s` (and slower when `is_edible`, e.g., `0.45s`).
  * Add a `1.5–2.0s` start/respawn freeze before ghosts begin moving so the player can orient and pick a direction.
  * Reduce AI pressure by adding a small chance for ghosts to pick a random valid turn, or by staggering when each corner ghost begins chasing.

### 1.2 Timer Expiration Causes Instant Full Game Over
* **Why it happens:** When `level.is_time_up()` becomes `True`, `Game.update()` immediately sets `self.game_over = True` instead of deducting a life and resetting the level.
* **Suggested solution:** Decide with your teammate whether time-up should end the run immediately (current behavior) or call `player.lose_life()` and reset the level timer/positions if lives remain.

### 1.3 Post-Pause Movement Burst
* **Why it happens:** `Game.toggle_pause()` shifts `level.start_time`, `edible_start_time`, and `ghost.eaten_time` forward by the paused duration, but does **not** shift `player_last_move_time` or `ghost_last_move_time`. After any pause longer than `0.20s`, both player and ghosts can move immediately on the very first resumed frame.
* **Suggested solution:** In `toggle_pause()` on resume, also add the paused duration to `self.player_last_move_time` and `self.ghost_last_move_time`.

### 1.4 Super Pellets Spawn on Ghost Home Corners
* **Why it happens:** `Game.setup_level()` places the 4 Power Pellets directly on the 4 ghost starting positions, making them risky to grab early in a level.
* **Suggested solution:** Keep them there if intended as high-risk/high-reward corners, or place them on nearby open walkable tiles a few steps away from the ghost spawns.

### 1.5 `config.pacgum` Is Ignored
* **Why it happens:** `Game.setup_level()` places a regular pellet on every walkable connected tile (excluding player and ghost spawns) instead of capping or sampling to `config.pacgum`.
* **Suggested solution:** Either remove the unused config field or sample/limit regular pellet placement to `config.pacgum` in `setup_level()`.

### 1.6 Overwritten Turn Buffer
* **Why it happens:** Pressing two direction keys quickly before the next movement tick overwrites `Player.next_direction`, so only the most recent key press is kept.
* **Suggested solution:** Acceptable for simple arcade feel; if you want tighter cornering, keep a small queue (or only overwrite when the new input differs from the current direction).

### 1.7 Head-On Tile Swaps Count as Collisions
* **Why it happens:** `check_ghost_collisions()` checks both same-tile overlap and tile swaps (anti-tunneling). At fast speeds, crossing paths with a ghost in a corridor can feel sudden.
* **Suggested solution:** Slowing down entity intervals (see **1.1**) makes tile swaps much easier to anticipate and avoid.

### 1.8 No Fallback Maze on Generation Failure
* **Why it happens:** `MazeAdapter` raises `RuntimeError` or `ValueError` if `mazegenerator` fails or spawns are invalid. Currently `run_game()` prints to the terminal and jumps back to `"Menu"` with no on-screen error message.
* **Suggested solution:** Keep the `try/except (RuntimeError, ValueError)` guard in `PacManApp.run_game()` and optionally show a brief error banner before returning to `"Menu"`.

### 1.9 Unimplemented Cheats & Minor Typing/Naming Gaps
* **Issues:**
  * `pacman/core/cheats.py` is still a docstring-only stub.
  * `pacman/core/scoring.py` defines `Scoring` (named `Scorer` in `management/class_management.md`).
  * `Game.get_state()` is typed as `-> dict` instead of `-> dict[str, Any]`.
  * `pacman/entities/player.py` compares `self.direction` to raw integers (`1, 2, 4, 8`) instead of importing `UP, RIGHT, DOWN, LEFT`.
  * `pacman/core/game.py` has a minor typo in `"Invalide or duplicate ghost starting position"`.
* **Suggested solution:** Fix these gradually before final `flake8` / `mypy` checks.

---

## 2. Rendering & Animation (`pacman/ui/renderer.py`)

### 2.1 Ghosts Appear to Flash / Twitch
* **Why it happens:** Using PNG sprites does **not** cause flashing. Flickering comes from:
  1. **The 2px vertical bounce (`offset_anim_y`)** shifting the entire ghost (dome, eyes, pupils, and body) up and down 6 times per second.
  2. **Opaque black backgrounds on exported PNGs:** If a sprite lacks real alpha transparency, `.convert_alpha()` keeps the `#000000` square opaque, briefly clipping over cyan wall lines or pellets when the ghost moves.
  3. **Uncapped FPS or double `pygame.display.update()` calls:** If `clock.tick(60)` is missing, `anim_timer` cycles too fast and turns animations into a strobe.
* **Suggested solutions:**
  * Remove the `offset_anim_y` bounce in `draw_ghosts()` (or slow `anim_timer` down and reduce it to `1px`).
  * Call `.set_colorkey((0, 0, 0))` right after loading each sprite if the PNGs are not truly transparent (ensuring pupils use `#1A1A2E`, not pure `#000000`).
  * Keep exactly **one** `pygame.display.update()` and **one** `self.clock.tick(60)` per game loop iteration.
  * **Alternative:** Draw ghosts with Pygame primitives (circle dome + rect body + 3 small scalloped bottom circles) so only the feet animate while the head and eyes stay still.

### 2.2 Pac-Man Chews While Standing Still
* **Why it happens:** `anim_timer` keeps toggling between `player_open` and `player_closed` even when `player["direction"] == 0` or stopped against a wall.
* **Suggested solution:** Keep `player_open` (or `player_closed`) static whenever `direction == 0`, and only toggle mouth frames when moving.

### 2.3 Off-Center Pac-Man Wobble on Turns
* **Why it happens:** If `pacman_open.png` and `pacman_closed.png` are not perfectly centered inside a square `1:1` canvas, `rotate(90)` / `rotate(-90)` / `flip()` shifts the sprite slightly off-center.
* **Suggested solution:** Ensure both PNGs are strictly square (`1:1`) with even margins on all four sides.

### 2.4 Repeated Per-Frame Rotations
* **Why it happens:** `draw_player()` calls `pygame.transform.rotate()` and `pygame.transform.flip()` every frame at 60 FPS, creating new surfaces unnecessarily.
* **Suggested solution:** Pre-compute all 4 directional surfaces (`RIGHT`, `LEFT`, `UP`, `DOWN`) for both open and closed frames once inside `prepare_sprites()`.

### 2.5 Cramped Details on Larger Mazes
* **Why it happens:** `tile_size` shrinks dynamically for bigger grids, making fixed `2px` cyan wall lines look thick and shrinking `3px` eaten ghost eyes and dots out of proportion.
* **Suggested solution:** Scale line thickness and eye radius slightly relative to `tile_size` (with `max(1, ...)` lower bounds).

### 2.6 Potential HUD Text Overlap
* **Why it happens:** `draw_hud()` places `LEVEL` and `TIME` using fixed offsets (`WIDTH // 2 - 110` and `WIDTH // 2 + 110`), which can collide if scores grow long or the window width changes.
* **Suggested solution:** Use proportional spacing (e.g., `WIDTH * 0.35`, `WIDTH * 0.60`, or equal-width columns).

### 2.7 No Respawn Cue for Eaten Ghosts
* **Why it happens:** When `ghost["is_eaten"]` is `True`, only two small white circles are drawn during the `5s` respawn window with no countdown or visual warning.
* **Suggested solution:** Draw larger stylized eyes (with pupils) so they clearly read as "returning ghost" sprites; optionally blink them during the final second if you add a timer field later.

### 2.8 Un-Skippable Level-Clear Banner
* **Why it happens:** `show_level_completed()` locks gameplay for 120 frames (`2s`) and only handles `pygame.QUIT`.
* **Suggested solution:** Allow pressing `ENTER` or `SPACE` to skip the banner early if desired. (Because `next_level()` runs on the tick *after* `level_completed` is flagged, the next level's countdown timer waits until the banner finishes.)

---

## 3. Integration, Imports & Project Setup

### 3.1 Unwired `PauseScreen` Raises `NameError`
* **Why it happens:** Pressing `P` or `ESC` in `PacManApp.run_game()` calls `show_pause_screen(...)`, which is not yet implemented/imported.
* **Suggested solution:** Build `PauseScreen` in `pacman/ui/screens.py` (returning `"Resume"`, `"Menu"`, or `"Exit"`), import it in `pac_man.py`, call `game.toggle_pause()` once on entry, and call it a second time **only** when returning `"Resume"`.

### 3.2 `game_over` Fires for Both Loss and Victory
* **Why it happens:** Clearing the final level sets both `state["game_won"] = True` and `state["game_over"] = True`.
* **Suggested solution:** Always pass `state["game_won"]` as `is_victory` to `EndScreen.show_end_screen(state["score"], state["game_won"])`.

### 3.3 State Return String Mismatches
* **Why it happens:** Different screens may return slightly different strings (`"Menu"` vs `"Main Menu"`), or early quit from Pause might accidentally route into `show_end_screen()` and pollute `highscores.txt`.
* **Suggested solution:** Standardize return values across all UI classes (`"Menu"`, `"Start Game"`, `"Play Again"`, `"View Highscores"`, `"Resume"`, `"Exit"`) and never pass paused/aborted runs to `EndScreen`.

### 3.4 Relative Asset & Config Paths
* **Why it happens:** `"config.json"`, `"pacman/highscores.txt"`, font paths, and sprite paths depend on running Python from the project root directory.
* **Suggested solution:** Always launch from `/home/aelmeski/Desktop/PacMan` (e.g., `python3 pac_man.py` or `python3 -m ...`), or resolve paths relative to `Path(__file__).resolve().parent`.

### 3.5 Stale Package in `site-packages` & Linter Warnings
* **Why it happens:** An older copy of `pacman` installed under `~/.local/lib/python3.13/site-packages/pacman` can shadow your local project folder, and `from pacman.ui.assets import *` triggers `flake8`/`mypy` issues.
* **Suggested solutions:**
  * Uninstall any stale copy with `python3.13 -m pip uninstall pacman`.
  * Verify active imports with: `python3 -c "import pacman.ui.assets as a; print(a.__file__)"`.
  * Replace wildcard imports (`import *`) in `menu.py` with explicit named imports.

### 3.6 Numpad Enter Ignored
* **Why it happens:** Checking only `pygame.K_RETURN` ignores the numpad Enter key.
* **Suggested solution:** Check `event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)` across menus and confirmation screens.