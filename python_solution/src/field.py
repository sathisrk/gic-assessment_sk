"""Field: the rectangular grid.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class Field:
    width: int
    height: int

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError(
                f"Field dimensions must be positive. "
                f"Got width={self.width}, height={self.height}."
            )

    def contains(self, position: Tuple[int, int]) -> bool:
        """Inclusive on the lower bound, exclusive on the upper. A 10x10
        field allows x in [0, 9] and y in [0, 9]."""
        x, y = position
        return 0 <= x < self.width and 0 <= y < self.height
