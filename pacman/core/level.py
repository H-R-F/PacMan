"""
Level Progression & Timer Manager.

Responsibility:
- Track progression through multi-level campaign (at least 10 levels).
- Apply a fixed seed for Level 1 and random seeds for subsequent levels.
- Manage countdown timer for each level (level_max_time from config).
- Determine behavior when the timer reaches zero.
- Preserve player score and remaining lives when transitioning across levels.
- Verify when all pacgums are eaten to trigger level victory.

Assigned Developer:
- P1
"""

from pacman.maze.adapter import MazeAdapter
import time


class Level:
    def __init__(
            self,
            level_number: int,
            size: tuple[int, int],
            seed: int,
            time_limit: int
    ) -> None:
        self.maze_adapter = MazeAdapter(
            size=size,
            perfect=False,
            seed=seed,
        )

        self.grid = self.maze_adapter.grid
        self.entry = self.maze_adapter.entry
        self.exit = self.maze_adapter.exit
        self.shortest_path = self.maze_adapter.shortest_path

        self.level_number = level_number
        self.time_limit = time_limit
        self.start_time = time.perf_counter()

    def is_time_up(self) -> bool:
        elapsed_time = time.perf_counter() - self.start_time
        return elapsed_time >= self.time_limit
