"""
Player (Pac-Man) Entity Class.

Responsibility:
- Handle Pac-Man mechanics:
  * Restrict movement strictly to corridors (prevent walking through walls).
  * Respond to user input (Arrow keys or WASD) with pre-turn direction buffering.
  * Maintain remaining lives (starting at configured count, typically 3).
  * Manage life loss and center-of-maze respawn upon touching a non-edible ghost.
  * Animate mouth chomp cycle based on current movement state and direction.

Assigned Developer:
- P1
"""


from pacman.entities.entity import Entity
from pacman.maze.grid import Grid

class Player(Entity):
    def __init__(
            self,
            x: int,
            y: int,
            grid: Grid,
            direction: int,
            lives: int = 3
            ) -> None:

        super().__init__(x, y)
        self.grid = grid
        self.direction = direction
        self.next_direction = direction
        self.lives = lives

        self.start_x = x
        self.start_y = y

    def set_direction(self, direction: int) -> None:
        self.next_direction = direction

    def update_position(self) -> None:
        if self.grid.can_move(self.x, self.y, self.next_direction):
            self.direction = self.next_direction

        if self.grid.can_move(self.x, self.y, self.direction):
            if self.direction == 1:
                next_x, next_y = self.x, self.y - 1
            elif self.direction == 2:
                next_x, next_y = self.x + 1, self.y
            elif self.direction == 4:
                next_x, next_y = self.x, self.y + 1
            elif self.direction == 8:
                next_x, next_y = self.x - 1, self.y

            self.x, self.y = next_x, next_y

    def lose_life(self) -> None:
        if self.lives > 0:
            self.lives -= 1

    def respawn(self) -> None:
      self.x = self.start_x
      self.y = self.start_y
      self.direction = 0
      self.next_direction = 0
        
        