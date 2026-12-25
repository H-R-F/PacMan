"""
Base Game Entity Class.

Responsibility:
- Provide common attributes and behaviors for dynamic maze actors:
  * Grid coordinates (row, col) and screen/sub-pixel positions (x, y).
  * Direction vectors (UP, DOWN, LEFT, RIGHT, NONE).
  * Speed constants and bounding box calculation for collision detection.
- Provide abstract interface for entity tick / update methods.

Assigned Developer:
- P1
"""


class Entity:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
        