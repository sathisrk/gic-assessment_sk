"""Car: position, facing direction, and the L/R/F primitives.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple


# (dx, dy) when moving one cell forward in each facing direction.
_DIRECTION_VECTORS = {
    "N": (0, 1),
    "E": (1, 0),
    "S": (0, -1),
    "W": (-1, 0),
}

# Lookup tables for rotation. Using maps rather than arithmetic — easier
# to read at the call site and equally fast for a 4-element domain.
_LEFT_OF = {"N": "W", "W": "S", "S": "E", "E": "N"}
_RIGHT_OF = {"N": "E", "E": "S", "S": "W", "W": "N"}

VALID_DIRECTIONS = frozenset(_DIRECTION_VECTORS.keys())
VALID_COMMANDS = frozenset({"L", "R", "F"})


@dataclass
class Car:
    name: str
    x: int
    y: int
    direction: str
    commands: str

    # Index of the next command to execute.
    command_index: int = 0

    # Collision metadata. None until the car has collided.
    collided_with: Optional[str] = None
    collided_at_step: Optional[int] = None
    collided_at_position: Optional[Tuple[int, int]] = None

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("Car name cannot be empty.")
        if self.direction not in VALID_DIRECTIONS:
            raise ValueError(
                f"Invalid direction '{self.direction}'. "
                f"Must be one of {sorted(VALID_DIRECTIONS)}."
            )
        if self.x < 0 or self.y < 0:
            raise ValueError("Initial coordinates must be non-negative.")
        for c in self.commands:
            if c not in VALID_COMMANDS:
                raise ValueError(
                    f"Invalid command character '{c}' in commands for car "
                    f"{self.name}. Allowed: L, R, F."
                )

    #tate queries 

    @property
    def position(self) -> Tuple[int, int]:
        return (self.x, self.y)

    @property
    def is_collided(self) -> bool:
        return self.collided_with is not None

    @property
    def has_commands_left(self) -> bool:
        return self.command_index < len(self.commands)

    @property
    def is_active(self) -> bool:
        return (not self.is_collided) and self.has_commands_left

    # intent

    def peek_next_command(self) -> Optional[str]:
        if not self.has_commands_left:
            return None
        return self.commands[self.command_index]

    def intended_next_position(self) -> Tuple[int, int]:
        """Where the car would land if its next command is F. Unchanged
        for L/R."""
        cmd = self.peek_next_command()
        if cmd != "F":
            return self.position
        dx, dy = _DIRECTION_VECTORS[self.direction]
        return (self.x + dx, self.y + dy)

    # mutations

    def rotate_left(self) -> None:
        self.direction = _LEFT_OF[self.direction]

    def rotate_right(self) -> None:
        self.direction = _RIGHT_OF[self.direction]

    def move_forward(self) -> None:
        """Move one cell in the current facing direction. No boundary check — caller is responsible."""
        dx, dy = _DIRECTION_VECTORS[self.direction]
        self.x += dx
        self.y += dy

    def advance_command_pointer(self) -> None:
        self.command_index += 1

    def mark_collision(
        self,
        other_name: str,
        step: int,
        position: Tuple[int, int],
    ) -> None:
        self.collided_with = other_name
        self.collided_at_step = step
        self.collided_at_position = position

    # presentation

    def status_line(self) -> str:
        if self.is_collided:
            x, y = self.collided_at_position  # type: ignore[misc]
            return (
                f"- {self.name}, collides with {self.collided_with} "
                f"at ({x},{y}) at step {self.collided_at_step}"
            )
        return f"- {self.name}, ({self.x},{self.y}) {self.direction}"

    def initial_line(self) -> str:
        return f"- {self.name}, ({self.x},{self.y}) {self.direction}, {self.commands}"
