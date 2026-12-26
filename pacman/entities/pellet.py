"""
Pellet Entities (Pacgums & Super-Pacgums).

Responsibility:
- Represent standard Pacgums (small score dots distributed across corridors).
- Represent Super-Pacgums positioned in the four maze corners.
- Provide collision bounds, consumption state, and score value.
- Trigger edible ghosts and a timer when a super-pacgum is consumed.

Assigned Developer:
- P1
"""

from pacman.entities.entity import Entity


class Pellet(Entity):
    def __init__(
            self,
            x: int,
            y: int,
            is_super: bool = False,
    ) -> None:
        super().__init__(x, y)
        self.is_super = is_super
        self.collected = False
