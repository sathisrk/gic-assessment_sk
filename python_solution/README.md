# Auto Driving Car Simulation

Command-line simulator implementing the spec in `auto_driving.md`. Cars are placed on a rectangular grid and given a string of L/R/F commands;
the simulator runs them step by step, ignoring out-of-bounds moves and detecting collisions.

## Running it

Requires Python 3.9 or newer. `pytest` is only needed for the tests.

From inside `python_solution/`:

    python -m src

That launches the interactive prompt described in the spec.

## Running the tests

    pip install -r requirements.txt
    pytest

Expect 62 passing tests. The two that mirror the worked examples from the spec are `test_spec_scenario_one_single_car` and
`test_spec_scenario_two_two_cars_collide` in `tests/test_simulation.py`.

## Layout

    src/
      car.py         Car state and L/R/F primitives
      field.py       Grid; answers "is this position inside me?"
      simulation.py  Step loop, boundary handling, collision detection
      cli.py         Prompts and input parsing — the only module doing I/O
      main.py        Entry point
    tests/
      test_*.py      Unit and end-to-end coverage

I/O is isolated in `cli.py` so the engine is fully testable. The Car doesn't know about the Field's boundaries — it returns its intended next
position and the Simulation decides whether to allow it. Same idea for the Field: it knows nothing about cars.




