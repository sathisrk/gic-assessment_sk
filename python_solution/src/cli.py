"""Command-line interface.
"""

from __future__ import annotations

from typing import Callable, Optional

from .car import Car, VALID_DIRECTIONS, VALID_COMMANDS
from .field import Field
from .simulation import Simulation, SimulationError


InputFn = Callable[[str], str]


WELCOME = "Welcome to Auto Driving Car Simulation!\n"
GOODBYE = "Thank you for running the simulation. Goodbye!"

POST_FIELD_MENU = (
    "Please choose from the following options:\n"
    "[1] Add a car to field\n"
    "[2] Run simulation"
)

POST_RUN_MENU = (
    "Please choose from the following options:\n"
    "[1] Start over\n"
    "[2] Exit"
)


class CLI:
    """One instance handles one full session, which may include multiple 'start over' rounds."""

    def __init__(
        self,
        input_fn: InputFn = input,
        print_fn: Callable[[str], None] = print,
    ) -> None:
        self._input = input_fn
        self._print = print_fn

    #  top-level loop 
    def run(self) -> None:
        while True:
            self._print(WELCOME)
            simulation = self._setup_field_and_cars()
            simulation.run()
            self._print_results(simulation)
            if not self._ask_start_over():
                self._print(GOODBYE)
                return

    #  session pieces 
    def _setup_field_and_cars(self) -> Simulation:
        field = self._prompt_field()
        self._print(f"You have created a field of {field.width} x {field.height}.\n")
        simulation = Simulation(field)

        while True:
            choice = self._prompt_menu(POST_FIELD_MENU, valid={"1", "2"})
            if choice == "1":
                self._add_car_flow(simulation)
            else:
                # Edge case: 'run' with zero cars is allowed; produces an
                # empty result list.
                return simulation

    def _add_car_flow(self, simulation: Simulation) -> None:
        while True:
            name = self._input("Please enter the name of the car:\n").strip()
            if not name:
                self._print("Car name cannot be empty. Please try again.\n")
                continue
            break

        while True:
            position_str = self._input(
                f"Please enter initial position of car {name} in x y Direction format:\n"
            ).strip()
            parsed = self._parse_position(position_str)
            if parsed is None:
                self._print(
                    "Invalid position. Expected: '<x> <y> <N|S|E|W>'. Please try again.\n"
                )
                continue
            x, y, direction = parsed
            break

        while True:
            commands = self._input(f"Please enter the commands for car {name}:\n").strip()
            if not all(c in VALID_COMMANDS for c in commands):
                self._print(
                    "Invalid commands. Only the characters L, R, F are allowed. Please try again.\n"
                )
                continue
            break

        try:
            car = Car(name=name, x=x, y=y, direction=direction, commands=commands)
            simulation.add_car(car)
        except (ValueError, SimulationError) as exc:
            self._print(f"Could not add car: {exc}\n")
            return

        self._print("Your current list of cars are:")
        for line in simulation.list_lines():
            self._print(line)
        self._print("")

    def _print_results(self, simulation: Simulation) -> None:
        self._print("Your current list of cars are:")
        for line in simulation.list_lines():
            self._print(line)
        self._print("")
        self._print("After simulation, the result is:")
        for line in simulation.result_lines():
            self._print(line)
        self._print("")

    def _ask_start_over(self) -> bool:
        choice = self._prompt_menu(POST_RUN_MENU, valid={"1", "2"})
        return choice == "1"

    #  input parsing 
    def _prompt_field(self) -> Field:
        while True:
            text = self._input(
                "Please enter the width and height of the simulation field in x y format:\n"
            ).strip()
            parts = text.split()
            if len(parts) != 2:
                self._print("Expected two integers separated by a space. Please try again.\n")
                continue
            try:
                w, h = int(parts[0]), int(parts[1])
            except ValueError:
                self._print("Width and height must be integers. Please try again.\n")
                continue
            try:
                return Field(width=w, height=h)
            except ValueError as exc:
                self._print(f"{exc} Please try again.\n")

    def _prompt_menu(self, menu_text: str, valid: set) -> str:
        while True:
            self._print(menu_text)
            choice = self._input("").strip()
            if choice in valid:
                return choice
            self._print(f"Please enter one of: {', '.join(sorted(valid))}.\n")

    @staticmethod
    def _parse_position(text: str) -> Optional[tuple]:
        parts = text.split()
        if len(parts) != 3:
            return None
        try:
            x = int(parts[0])
            y = int(parts[1])
        except ValueError:
            return None
        direction = parts[2].upper()
        if direction not in VALID_DIRECTIONS:
            return None
        if x < 0 or y < 0:
            return None
        return x, y, direction
