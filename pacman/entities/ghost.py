"""
Ghost Entity & Autonomous AI Logic.

Responsibility:
- Implement 4 individual ghosts with distinct starting corners and personalities.
- Manage Ghost behavioral states:
  * CHASE: Autonomously navigate corridors targeting the player (BFS, distance, heuristic).
  * FRIGHTENED / EDIBLE: Run away from player when super-pacgum is consumed, flash color, slower speed.
  * EATEN: Return / respawn to assigned starting corner after a cooldown (5 to 10 seconds).
- Ensure ghosts strictly move along corridors and do not get stuck or cluster indefinitely.

Assigned Developer:
- P1
"""

from pacman.entities.entity import Entity
from pacman.entities.player import Player
from pacman.maze.grid import Grid, UP, RIGHT, DOWN, LEFT


class Ghost(Entity):
    def __init__(
            self,
            id: str,
            x: int,
            y: int,
            start_x: int,
            start_y: int,
            grid: Grid,
            direction: int,
            player: Player,
    ) -> None:

        super().__init__(x, y)
        self.id = id
        self.start_x = start_x
        self.start_y = start_y
        self.grid = grid
        self.direction = direction
        self.player = player
        self.is_edible = False
        self.is_eaten = False
        self.eaten_time: float | None = None

    def get_target(self) -> tuple[int, int]:
        """Return the tile this ghost wants to reach."""
        player = (self.player.x, self.player.y)
        dist = abs(self.x - self.player.x) + abs(self.y - self.player.y)

        offsets = {UP: (0, -1), RIGHT: (1, 0), DOWN: (0, 1), LEFT: (-1, 0)}
        dx, dy = offsets.get(self.player.direction, (0, 0))

        target = player
        if self.id == 'top_right' and dist > 4:      # ambush in front
            target = (player[0] + 4 * dx, player[1] + 4 * dy)
        elif self.id == 'bottom_left' and dist > 4:  # follow from behind
            target = (player[0] - 4 * dx, player[1] - 4 * dy)
        elif self.id == 'bottom_right' and dist <= 6:  # shy: go home
            target = (self.start_x, self.start_y)

        if not self.grid.is_walkable(*target) or target == (self.x, self.y):
            return player
        return target

    def find_path(self) -> list[tuple[int, int]]:
        start = (self.x, self.y)
        target = self.get_target()

        directions = [UP, RIGHT, DOWN, LEFT]

        queue = [start]
        visited = {start}
        parent = {start: start}

        while queue:
            current = queue.pop(0)

            if current == target:
                break

            for direction in directions:
                if self.grid.can_move(current[0], current[1], direction):
                    x, y = current

                    if direction == UP:
                        next_position = (x, y - 1)
                    elif direction == RIGHT:
                        next_position = (x + 1, y)
                    elif direction == DOWN:
                        next_position = (x, y + 1)
                    elif direction == LEFT:
                        next_position = (x - 1, y)

                    if next_position not in visited:
                        visited.add(next_position)
                        queue.append(next_position)
                        parent[next_position] = current

        if target not in parent:
            return []

        path = []
        current = target

        while current != start:
            path.append(current)
            current = parent[current]

        path.reverse()
        return path

    def get_next_position(self) -> tuple[int, int] | None:
        path = self.find_path()

        if not path:
            return None

        return path[0]

    def find_distances(self) -> dict[tuple[int, int], int]:
        start = (self.player.x, self.player.y)

        queue = [start]
        distance = {start: 0}

        while queue:
            current = queue.pop(0)

            for direction in [UP, RIGHT, DOWN, LEFT]:
                if self.grid.can_move(current[0], current[1], direction):
                    x, y = current

                    if direction == UP:
                        next_position = (x, y - 1)
                    elif direction == RIGHT:
                        next_position = (x + 1, y)
                    elif direction == DOWN:
                        next_position = (x, y + 1)
                    elif direction == LEFT:
                        next_position = (x - 1, y)

                    if next_position not in distance:
                        distance[next_position] = distance[current] + 1
                        queue.append(next_position)

        return distance

    def flee(self) -> tuple[int, int] | None:
        distances = self.find_distances()

        possible_moves = []

        for direction in [UP, RIGHT, DOWN, LEFT]:
            if self.grid.can_move(self.x, self.y, direction):
                if direction == UP:
                    next_position = (self.x, self.y - 1)
                elif direction == RIGHT:
                    next_position = (self.x + 1, self.y)
                elif direction == DOWN:
                    next_position = (self.x, self.y + 1)
                elif direction == LEFT:
                    next_position = (self.x - 1, self.y)

                if next_position in distances:
                    possible_moves.append(next_position)

        if not possible_moves:
            return None

        return max(possible_moves, key=lambda position: distances[position])

    def move(self) -> None:
        if self.is_eaten:
            return

        if self.is_edible:
            next_position = self.flee()
        else:
            next_position = self.get_next_position()

        if next_position is not None:
            old_x, old_y = self.x, self.y
            new_x, new_y = next_position

            if new_x > old_x:
                self.direction = RIGHT
            elif new_x < old_x:
                self.direction = LEFT
            elif new_y > old_y:
                self.direction = DOWN
            elif new_y < old_y:
                self.direction = UP

            self.x, self.y = next_position
