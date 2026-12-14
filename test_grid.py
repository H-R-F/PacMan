from mazegenerator import MazeGenerator
from pacman.maze.grid import Grid, UP, RIGHT, DOWN, LEFT

generator = MazeGenerator(
    size=(15, 15),
    perfect=False,
    seed=42
)


# try:
#     grid = Grid([])
#     grid = Grid([[]])
#     grid = Grid([[[],[]],[[]],[],])
#     grid = Grid([[0, 15]])  # valid
#     grid = Grid([[20]])     # invalid
#     grid = Grid([[-1]])     # invalid
# except ValueError as error:
#     print("Caught ValueError:", error)


grid = Grid(generator.maze)




print("Cell (0, 0):")
print("UP:", grid.can_move(0, 0, UP))
print("RIGHT", grid.can_move(0, 0, RIGHT))
print("DOWN", grid.can_move(0, 0, DOWN))
print("LEFT", grid.can_move(0, 0, LEFT))

print()

print("Cell (1, 0):")
print("UP:", grid.can_move(1, 0, UP))
print("RIGHT:", grid.can_move(1, 0, RIGHT))
print("DOWN:", grid.can_move(1, 0, DOWN))
print("LEFT:", grid.can_move(1, 0, LEFT))

print()

print("Cell (4, 5):")
print("Walkable:", grid.is_walkable(4, 5))
print("UP:", grid.can_move(4, 5, UP))
print("RIGHT:", grid.can_move(4, 5, RIGHT))
print("DOWN:", grid.can_move(4, 5, DOWN))
print("LEFT:", grid.can_move(4, 5, LEFT))

print()

print("\nAsymmetric passage test:")

test_maze = [
    [0, 8],
]

test_grid = Grid(test_maze)

print("RIGHT:", test_grid.can_move(0, 0, RIGHT))

