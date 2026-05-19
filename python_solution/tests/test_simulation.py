"""Tests for the Simulation engine.
"""

import pytest

from src.car import Car
from src.field import Field
from src.simulation import Simulation, SimulationError



# Spec scenario 1: single car ends at (5,4) facing South.


def test_spec_scenario_one_single_car():
    sim = Simulation(Field(width=10, height=10))
    sim.add_car(Car(name="A", x=1, y=2, direction="N", commands="FFRFFFFRRL"))
    sim.run()
    a = sim.cars[0]
    assert a.position == (5, 4)
    assert a.direction == "S"
    assert a.is_collided is False
    assert a.status_line() == "- A, (5,4) S"



# Spec scenario 2: A and B collide at (5,4) on step 7.


def test_spec_scenario_two_two_cars_collide():
    sim = Simulation(Field(width=10, height=10))
    sim.add_car(Car(name="A", x=1, y=2, direction="N", commands="FFRFFFFRRL"))
    sim.add_car(Car(name="B", x=7, y=8, direction="W", commands="FFLFFFFFFF"))
    sim.run()
    a, b = sim.cars
    assert a.is_collided and b.is_collided
    assert a.collided_with == "B"
    assert b.collided_with == "A"
    assert a.collided_at_position == (5, 4)
    assert b.collided_at_position == (5, 4)
    assert a.collided_at_step == 7
    assert b.collided_at_step == 7
    assert a.status_line() == "- A, collides with B at (5,4) at step 7"
    assert b.status_line() == "- B, collides with A at (5,4) at step 7"



# Boundary handling


def test_forward_at_south_boundary_is_ignored():
    sim = Simulation(Field(width=5, height=5))
    sim.add_car(Car(name="A", x=0, y=0, direction="S", commands="F"))
    sim.run()
    # Command consumed, but position unchanged because move is out of bounds.
    assert sim.cars[0].position == (0, 0)
    assert sim.cars[0].direction == "S"

def test_forward_at_north_boundary_is_ignored():
    sim = Simulation(Field(width=5, height=5))
    # In a 5x5 field, top-right is (4,4)
    sim.add_car(Car(name="A", x=4, y=4, direction="N", commands="F"))
    sim.run()
    assert sim.cars[0].position == (4, 4)

def test_forward_at_west_boundary_is_ignored():
    sim = Simulation(Field(width=5, height=5))
    sim.add_car(Car(name="A", x=0, y=2, direction="W", commands="F"))
    sim.run()
    assert sim.cars[0].position == (0, 2)

def test_forward_at_east_boundary_is_ignored():
    sim = Simulation(Field(width=5, height=5))
    sim.add_car(Car(name="A", x=4, y=2, direction="E", commands="F"))
    sim.run()
    assert sim.cars[0].position == (4, 2)



# Different command-string lengths


def test_short_car_stops_long_car_keeps_going():
    """A has 1 command, B has 5. After step 1, A is done. B continues."""
    sim = Simulation(Field(width=10, height=10))
    sim.add_car(Car(name="A", x=0, y=0, direction="N", commands="F"))
    sim.add_car(Car(name="B", x=5, y=5, direction="N", commands="FFFFF"))
    sim.run()
    assert sim.cars[0].position == (0, 1)  
    assert sim.cars[1].position == (5, 9)  



# Configuration errors


def test_duplicate_name_rejected():
    sim = Simulation(Field(width=10, height=10))
    sim.add_car(Car(name="A", x=0, y=0, direction="N", commands=""))
    with pytest.raises(SimulationError):
        sim.add_car(Car(name="A", x=1, y=1, direction="N", commands=""))

def test_starting_outside_field_rejected():
    sim = Simulation(Field(width=5, height=5))
    with pytest.raises(SimulationError):
        sim.add_car(Car(name="A", x=10, y=10, direction="N", commands=""))

def test_same_starting_position_rejected():
    sim = Simulation(Field(width=10, height=10))
    sim.add_car(Car(name="A", x=2, y=2, direction="N", commands=""))
    with pytest.raises(SimulationError):
        sim.add_car(Car(name="B", x=2, y=2, direction="S", commands=""))



# Collision corner cases


def test_collided_car_does_not_continue():
    """After A and B collide, neither should process further commands."""
    sim = Simulation(Field(width=10, height=10))
    # Both pointing at each other, will meet at (5,5) on step 1
    sim.add_car(Car(name="A", x=4, y=5, direction="E", commands="FFFF"))
    sim.add_car(Car(name="B", x=5, y=5, direction="N", commands=""))  # parked at (5,5)
    sim.run()
    # A moves to (5,5), collides with parked B.
    assert sim.cars[0].is_collided
    assert sim.cars[1].is_collided
    assert sim.cars[0].command_index == 1  # only consumed one command
    # A should still have remaining commands but not have used them.
    assert sim.cars[0].has_commands_left is True
    assert sim.cars[0].is_active is False

def test_three_car_pileup():
    """Three cars converge on the same point. All end up collided."""
    sim = Simulation(Field(width=10, height=10))
    sim.add_car(Car(name="A", x=4, y=5, direction="E", commands="F"))
    sim.add_car(Car(name="B", x=6, y=5, direction="W", commands="F"))
    sim.add_car(Car(name="C", x=5, y=4, direction="N", commands="F"))
    sim.run()
    for car in sim.cars:
        assert car.is_collided
        assert car.collided_at_position == (5, 5)
        assert car.collided_at_step == 1



# Empty simulation


def test_run_with_no_cars_does_nothing():
    sim = Simulation(Field(width=10, height=10))
    sim.run()  # should not raise
    assert sim.result_lines() == []
