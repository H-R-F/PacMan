"""
Maze Grid Matrix & Spatial Queries.

Responsibility:
- Maintain 2D grid matrix of cells (WALL, CORRIDOR, EMPTY).
- Compute critical locations:
  * Center coordinate (for Pac-Man spawn and respawn).
  * 4 Corner coordinates (for Super-pacgums and Ghosts starting points).
  * Valid corridor tiles for regular pacgum placement.
- Check tile traversability and wall collisions for moving entities.

Assigned Developer:
- P1
"""



UP = 1
RIGHT = 2
DOWN = 4
LEFT = 8

OPPOSITE = {
    UP : DOWN,
    RIGHT: LEFT,
    DOWN: UP,
    LEFT: RIGHT
}

class Grid:
    def __init__(self, maze: list[list[int]]) -> None:
        if not maze:
            raise ValueError("Maze cannot be empty")

        width = len(maze[0])

        if width == 0:
            raise ValueError("Maze rows cannot be empty")

        for row in maze:
            if len(row) != width:
                raise ValueError("All maze rows must have the same length")
            for cell in row:
                if type(cell) is not int or not 0 <=  cell <= 15:
                    raise ValueError("Invalid maze cell value")
     
        self.maze = maze

    def is_walkable(self, x:int, y:int) -> bool:
        height = len(self.maze)
        width = len(self.maze[0])

        if x < 0 or x >= width:
            return False

        if y < 0 or y >= height:
            return False
      
        if self.maze[y][x] == 15:
            return False

        return True

    def can_move(self, x:int, y:int, direction: int) -> bool:
        if not self.is_walkable(x, y):
            return False

        if direction == UP:
            next_x, next_y = x, y - 1
        elif direction == RIGHT:
            next_x, next_y = x + 1, y
        elif direction == DOWN:
            next_x, next_y = x, y + 1
        elif direction == LEFT:
            next_x, next_y = x - 1, y
        else:
            return False

        if self.maze[y][x] & direction:
            return False

        if not self.is_walkable(next_x, next_y):
            return False

        if self.maze[next_y] [next_x] & OPPOSITE[direction]:
            return False

        return True
        