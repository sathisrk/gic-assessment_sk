"""Simulation engine.

Owns the field and the list of cars and steps them forward one command at a time. Rules from the spec:

  1. At each step, every car executes one command in add order.
  2. An F that would leave the field is dropped but still consumed.
  3. After a car's move, if it shares a cell with another car, both are flagged as collided and stop processing further commands.
  4. The simulation ends when every car has either collided or run out of commands.
"""

from __future__ import annotations

from typing import List

from .car import Car
from .field import Field


class SimulationError(Exception):
    """Raised when the simulation is misconfigured (duplicate names, cars starting outside the field, overlapping starts)."""


class Simulation:
    def __init__(self, field: Field) -> None:
        self._field = field
        self._cars: List[Car] = []

    #  configuration 

    @property
    def field(self) -> Field:
        return self._field

    @property
    def cars(self) -> List[Car]:
        # Return a fresh list to avoid external mutation; Car objects
        # themselves are still shared since callers may want to read state.
        return list(self._cars)

    def add_car(self, car: Car) -> None:
        if any(c.name == car.name for c in self._cars):
            raise SimulationError(f"A car named '{car.name}' already exists.")
        if not self._field.contains(car.position):
            raise SimulationError(
                f"Car '{car.name}' starts at {car.position}, which is outside "
                f"a {self._field.width}x{self._field.height} field."
            )
        for existing in self._cars:
            if existing.position == car.position:
                raise SimulationError(
                    f"Car '{car.name}' starts at the same position as "
                    f"'{existing.name}': {car.position}."
                )
        self._cars.append(car)

    #  execution 

    def run(self) -> None:
        if not self._cars:
            return

        # Outer bound = longest command string. Belt-and-braces against
        # any bug that would otherwise leave a car perpetually active.
        max_steps = max(len(c.commands) for c in self._cars)

        for step in range(1, max_steps + 1):
            any_active = False
            for car in self._cars:
                if not car.is_active:
                    continue
                any_active = True
                self._execute_one_command(car, step)
            if not any_active:
                break

    def _execute_one_command(self, car: Car, step: int) -> None:
        cmd = car.peek_next_command()
        if cmd is None:
            return

        if cmd == "L":
            car.rotate_left()
        elif cmd == "R":
            car.rotate_right()
        elif cmd == "F":
            target = car.intended_next_position()
            if self._field.contains(target):
                car.move_forward()
            # else: command silently dropped per the spec.
        else:
            # Unreachable: Car validated commands on construction.
            raise SimulationError(f"Unknown command '{cmd}' for car {car.name}.")

        car.advance_command_pointer()
        self._check_collisions_for(car, step)

    def _check_collisions_for(self, mover: Car, step: int) -> None:
        if mover.is_collided:
            return
        for other in self._cars:
            if other is mover or other.position != mover.position:
                continue
            mover.mark_collision(
                other_name=other.name,
                step=step,
                position=mover.position,
            )
            # Don't overwrite an existing collision record on `other`;
            # if three cars converge, the earlier collision wins.
            if not other.is_collided:
                other.mark_collision(
                    other_name=mover.name,
                    step=step,
                    position=mover.position,
                )
            return

    #  reporting 

    def list_lines(self) -> List[str]:
        return [c.initial_line() for c in self._cars]

    def result_lines(self) -> List[str]:
        return [c.status_line() for c in self._cars]
