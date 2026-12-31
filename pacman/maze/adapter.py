"""
External A-Maze-ing Package Adapter.

Responsibility:
- Integrate the external third-party 'A-Maze-ing' package without modifying its code.
- Enforce the required generator parameter: PERFECT = False (to produce looping corridors).
- Translate external maze structure (graph, matrix, or custom objects) into internal Grid format.
- Provide clean fallback / error recovery if external generator fails or crashes.

Assigned Developer:
- P1
"""

from mazegenerator import MazeGenerator
from pacman.maze.grid import Grid


class MazeAdapter:
    def __init__(
        self,
        size: tuple[int, int] = (15, 15),
        perfect: bool = False,
        seed: int = 0
    ) -> None:
        try:
            self.generator = MazeGenerator(
                size=size,
                perfect=perfect,
                seed=seed
            )
        except Exception as error:
            raise RuntimeError(
                f"Failed to generate maze with size={size}, seed={seed}"
            ) from error

        try:
            self.grid = Grid(self.generator.maze)
        except (ValueError, TypeError, AttributeError) as error:
            raise RuntimeError(
                "Generated maze has an invalid structure"
            ) from error

        try:
            self.entry = self.generator.maze_entry
            self.exit = self.generator.maze_exit
            self.shortest_path = self.generator.shortest_path
        except AttributeError as error:
            raise RuntimeError(
                "MazeGenerator output is missing required attributes"
            ) from error
