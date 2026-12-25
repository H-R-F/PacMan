"""
Pellet Entities (Pacgums & Super-Pacgums).

Responsibility:
- Represent standard Pacgums (small score dots distributed across corridors).
- Represent Super-Pacgums (power pellets positioned in the 4 corners of the maze).
- Provide collision bounding, consumption state (eaten / available), and score points value.
- Trigger ghosts edible state and timer when super-pacgum is consumed.

Assigned Developer:
- P1
"""

from pacman.entities.entity import Entity

class Pellet(Entity):
    def __init__(
            self, 
            x: int, 
            y:int,
            is_super: bool = False,
            ) -> None:
        super().__init__(x, y)
        self.is_super = is_super
        self.collected = False
