"""
Main Game Controller & State Machine.

Responsibility:
- Maintain current game state (e.g., MAIN_MENU, PLAYING, PAUSED, GAME_OVER, VICTORY).
- Coordinate the primary game loop:
  * Event handling (keyboard input WASD / Arrow keys, pause toggle, cheat activations).
  * State updates (player move, ghost AI tick, collision detection, timers).
  * Frame rendering coordination with UI module.
- Manage transition when player loses a life, respawning at maze center.
- Handle end-of-game conditions (all levels won or all lives lost).

Assigned Developer:
- P1 (with UI integration support from P2)
"""

import random
import time

from pathlib import Path

from pacman.maze.grid import UP, RIGHT, DOWN, LEFT
from pacman.entities.player import Player
from pacman.entities.ghost import Ghost
from pacman.entities.pellet import Pellet
from pacman.core.scoring import Scoring
from pacman.core.level import Level

from pacman.config.loader import ConfigLoader

class Game():
    def __init__(self):
        config_path = Path(__file__).resolve().parent.parent.parent / "config.json"   
        self.config = ConfigLoader().load_config(config_path)

        self.current_level = 0

        self.scoring = Scoring()
        self.game_over = False
        self.level_completed = False

        self.player_move_interval = 0.15
        self.ghost_move_interval = 0.20

        self.remaining_lives = self.config.lives
        self.game_won = False

        self.setup_level()


    def setup_level(self) -> None:
        self.level_config = self.config.levels[self.current_level]

        width = self.level_config.width
        height = self.level_config.height

        if self.current_level == 0:
            self.current_seed = self.config.seed
        else:
            self.current_seed = random.randint(1, 2147483647)
    
        self.level = Level(
            level_number=self.current_level + 1,
            size=(width, height),
            seed= self.current_seed,
            time_limit=self.config.level_max_time
        )

        self.grid = self.level.grid

        



        self.player_last_move_time = time.perf_counter()
        self.ghost_last_move_time = time.perf_counter()


        player_x = width // 2
        player_y = height // 2
        player_start = self.get_start((player_x, player_y))
        if player_start is None:
            raise ValueError("No valid starting position found in maze")
        self.player = Player(player_start[0], player_start[1], self.grid, 0, self.remaining_lives)

        corners = {
            'top_left': (0, 0),
            'top_right': (width -1 , 0),
            'bottom_left': (0, height - 1),
            'bottom_right': (width - 1, height - 1),
        }

        position = set()
        for corner in corners.values():
            if corner is None or corner in position:
                raise ValueError("Invalide or duplicate ghost starting position")
            
            position.add(corner)


        ghost_starts = {}

        for name, corner in corners.items():
            start = self.get_start(corner)

            if start is None:
                raise ValueError("No valid Ghost starting position found")

            ghost_starts[name] = start

        if len(set(ghost_starts.values())) != 4:
            raise ValueError("Ghost starting positions must be unique")

        if (self.player.x, self.player.y) in ghost_starts.values():
            raise ValueError("Player and Ghost cannot share starting position")


        ghosts = {
            'ghost_top_left': {
                'id': 'top_left',
                'start': ghost_starts['top_left'],
                'direction': self.set_direction_ghost(ghost_starts['top_left'])
            },
            'ghost_top_right': {
                'id': 'top_right',
                'start': ghost_starts['top_right'],
                'direction': self.set_direction_ghost(ghost_starts['top_right'])
            },
            'ghost_bottom_left': {
                'id': 'bottom_left',
                'start': ghost_starts['bottom_left'],
                'direction': self.set_direction_ghost(ghost_starts['bottom_left'])
            },
            'ghost_bottom_right': {
                'id': 'bottom_right',
                'start': ghost_starts['bottom_right'],
                'direction': self.set_direction_ghost(ghost_starts['bottom_right'])
            }
        }

        self.ghosts: list[Ghost] = []

        for ghost in ghosts.values():
            self.ghosts.append(
                Ghost(
                    id = ghost['id'],
                    x= ghost['start'][0],
                    y= ghost['start'][1],
                    start_x= ghost['start'][0],
                    start_y= ghost['start'][1],
                    direction= ghost['direction'],
                    grid= self.grid,
                    player= self.player
                )
            )

        normal_pellet_positions = []

        for y in range(height):
            for x in range(width):
                if ((x, y) not in ghost_starts.values() 
                    and self.grid.is_walkable(x, y)
                    and any(self.grid.can_move(x, y, dire) for dire in [UP, RIGHT, DOWN, LEFT])
                    and (x, y) != (self.player.x, self.player.y)): 
                    normal_pellet_positions.append((x, y))

        self.pellets: list[Pellet]= []
        
        for pellet in normal_pellet_positions:
            self.pellets.append(
                Pellet(pellet[0], pellet[1])
            )

        for corn_pellet in ghost_starts.values():
            self.pellets.append(
                Pellet(corn_pellet[0], corn_pellet[1], True)
            )


        self.edible_start_time = None
        self.level_completed = False

    def next_level(self) -> None:
        if self.current_level + 1 >= len(self.config.levels):
            self.game_won = True
            self.game_over = True
            return

        self.current_level += 1
        self.setup_level()

        
    def collect_pellets(self) -> None:
        for pellet in self.pellets:
            if ((pellet.x, pellet.y) == (self.player.x, self.player.y) 
                and not pellet.collected):
                pellet.collected = True
                if not pellet.is_super:
                    self.scoring.add_point(self.config.points_per_pacgum)
                else:
                    self.scoring.add_point(self.config.points_per_super_pacgum)
                    self.edible_start_time = time.perf_counter()
                    for ghost in self.ghosts:
                        if not ghost.is_eaten:
                            ghost.is_edible = True


    def update_ghost_mode(self) -> None:
        if self.edible_start_time is None:
            return

        elapsed = time.perf_counter() - self.edible_start_time

        if elapsed >= 10:
            for ghost in self.ghosts:
                if not ghost.is_eaten:
                    ghost.is_edible = False

            self.edible_start_time = None



    def set_direction_ghost(self, cell :tuple[int, int]) -> int:
        valid_direction = []

        for direction in [UP, RIGHT, DOWN, LEFT]:
            if self.grid.can_move(cell[0], cell[1], direction):
                valid_direction.append(direction)

        if not valid_direction:
            raise ValueError("Ghost has no valid starting direction")

        return random.choice(valid_direction)
        

    def get_start(self, cell: tuple[int, int]) -> tuple[int, int] | None:

        start = (cell[0], cell[1])
        queue = [start]
        visited = {start}

        height = len(self.grid.maze)
        width = len(self.grid.maze[0])

        while queue:
            current = queue.pop(0)

            if self.grid.is_walkable(current[0], current[1]):
                return current
            else:
                neighbors = [
                    (current[0] + 1, current[1]),
                    (current[0], current[1] + 1),
                    (current[0] - 1, current[1]),
                    (current[0], current[1] - 1),
                ]

                for neighbor in neighbors:
                    if (0 <= neighbor[0] < width and 0 <= neighbor[1] < height and
                        neighbor not in visited):
                        visited.add(neighbor)
                        queue.append(neighbor)
        
        return None

    def check_ghost_collisions(self, player_old_positions: tuple[int, int], ghost_old_positions: list[tuple[int, int]]) -> None:
        for index, ghost in enumerate(self.ghosts):
            ghost_old = ghost_old_positions[index]

            same_position = (
                (ghost.x, ghost.y) == (self.player.x, self.player.y)
            )

            crossed_positions = (
                player_old_positions != (self.player.x, self.player.y)
                and ghost_old != (ghost.x, ghost.y)
                and player_old_positions == (ghost.x, ghost.y)
                and (self.player.x, self.player.y) == ghost_old
            )

            if not same_position and not crossed_positions:
                continue

            if ghost.is_eaten:
                continue

            if ghost.is_edible:
                ghost.is_eaten = True
                ghost.is_edible = False
                ghost.eaten_time = time.perf_counter()
                self.scoring.add_point(self.config.points_per_ghost)

            
            else:
                self.player.lose_life()
                self.remaining_lives = self.player.lives
            
                if self.player.lives > 0:
                    self.player.respawn()
            
                    for ghost in self.ghosts:
                        ghost.x, ghost.y = ghost.start_x, ghost.start_y
                        ghost.direction = self.set_direction_ghost((ghost.start_x, ghost.start_y))
                        ghost.is_edible = False
                        ghost.is_eaten = False
                        ghost.eaten_time = None
            
                    self.edible_start_time = None
                    break
                
                else:
                    self.game_over = True
                    break
                    
                    
    def update_eaten_ghosts(self) -> None:
        for ghost in self.ghosts:
            if ghost.is_eaten:
                elapsed = time.perf_counter() - ghost.eaten_time
                if elapsed >= 5:
                    ghost.is_eaten = False
                    ghost.x, ghost.y = ghost.start_x, ghost.start_y
                    ghost.direction = self.set_direction_ghost((ghost.start_x, ghost.start_y))
                    ghost.is_edible = self.edible_start_time is not None
                    ghost.eaten_time = None



    def can_player_move(self) -> bool:
        current_time = time.perf_counter()

        elapsed_time = current_time - self.player_last_move_time

        if elapsed_time >= self.player_move_interval:
            self.player_last_move_time = current_time
            return True

        return False    
    
    def can_ghost_move(self) -> bool:
        current_time = time.perf_counter()

        elapsed_time = current_time - self.ghost_last_move_time

        if elapsed_time >= self.ghost_move_interval:
            self.ghost_last_move_time = current_time
            return True

        return False

    def is_level_completed(self) -> bool:
        return all(pellet.collected for pellet in self.pellets)


    def update(self) -> None:
        if self.game_over:
            return

        if self.level_completed:
            self.next_level()
            return

        if self.level.is_time_up():
            self.game_over = True
            return

        self.update_ghost_mode()
        self.update_eaten_ghosts()
        
        player_can_move = self.can_player_move()
        ghosts_can_move = self.can_ghost_move()

        player_old_position = (self.player.x, self.player.y)
        ghost_old_positions = [
            (ghost.x, ghost.y) for ghost in self.ghosts
        ]

        if player_can_move:
            self.player.update_position()

        if ghosts_can_move:
            for ghost in self.ghosts:
                ghost.move()

        if player_can_move:
            self.collect_pellets()

        self.check_ghost_collisions(player_old_position, ghost_old_positions)

        if self.game_over:
            return

        if self.is_level_completed():
            self.level_completed = True
            return

    def handle_input(self, direction: int) -> None:
        if self.game_over:
            return

        self.player.set_direction(direction)

    def get_state(self) -> dict:
        state = {
            'maze' : self.grid.maze,
            'player': {
                'position': (self.player.x, self.player.y),
                'direction': self.player.direction,
                'lives': self.player.lives
            },
            'ghosts': [
                {
                    'id': ghost.id,
                    'position': (ghost.x, ghost.y),
                    'direction': ghost.direction,
                    'is_edible': ghost.is_edible,
                    'is_eaten': ghost.is_eaten
                }
                for ghost in self.ghosts
            ],
            'pellets': [
                {
                    'position': (pellet.x, pellet.y),
                    'is_super': pellet.is_super,
                    'collected': pellet.collected
                }
                for pellet in self.pellets
            ],
            'remaining_time': max(
                0,
                int(self.level.time_limit - (time.perf_counter() - self.level.start_time))
            ),
            'score': self.scoring.score,
            'level': self.current_level + 1,
            'game_won': self.game_won,
            'game_over': self.game_over,
            'level_completed': self.level_completed
        }

        return state
