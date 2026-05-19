"""Tests for the Car class."""

import pytest

from src.car import Car


class TestCarValidation:
    def test_valid_car_constructs(self):
        car = Car(name="A", x=1, y=2, direction="N", commands="FFR")
        assert car.position == (1, 2)
        assert car.direction == "N"
        assert car.commands == "FFR"

    def test_empty_name_rejected(self):
        with pytest.raises(ValueError):
            Car(name="", x=0, y=0, direction="N", commands="F")

    def test_bad_direction_rejected(self):
        with pytest.raises(ValueError):
            Car(name="A", x=0, y=0, direction="X", commands="F")

    def test_negative_coords_rejected(self):
        with pytest.raises(ValueError):
            Car(name="A", x=-1, y=0, direction="N", commands="F")
        with pytest.raises(ValueError):
            Car(name="A", x=0, y=-1, direction="N", commands="F")

    def test_bad_command_char_rejected(self):
        with pytest.raises(ValueError):
            Car(name="A", x=0, y=0, direction="N", commands="FZF")

    def test_empty_commands_allowed(self):
        # A parked car is fine.
        car = Car(name="A", x=0, y=0, direction="N", commands="")
        assert car.has_commands_left is False


class TestRotation:
    @pytest.mark.parametrize(
        "start,expected",
        [("N", "W"), ("W", "S"), ("S", "E"), ("E", "N")],
    )
    def test_rotate_left(self, start, expected):
        car = Car(name="A", x=0, y=0, direction=start, commands="")
        car.rotate_left()
        assert car.direction == expected

    @pytest.mark.parametrize(
        "start,expected",
        [("N", "E"), ("E", "S"), ("S", "W"), ("W", "N")],
    )
    def test_rotate_right(self, start, expected):
        car = Car(name="A", x=0, y=0, direction=start, commands="")
        car.rotate_right()
        assert car.direction == expected

    def test_four_lefts_is_identity(self):
        car = Car(name="A", x=0, y=0, direction="N", commands="")
        for _ in range(4):
            car.rotate_left()
        assert car.direction == "N"

    def test_four_rights_is_identity(self):
        car = Car(name="A", x=0, y=0, direction="N", commands="")
        for _ in range(4):
            car.rotate_right()
        assert car.direction == "N"


class TestMovement:
    @pytest.mark.parametrize(
        "direction,expected_delta",
        [("N", (0, 1)), ("E", (1, 0)), ("S", (0, -1)), ("W", (-1, 0))],
    )
    def test_move_forward(self, direction, expected_delta):
        car = Car(name="A", x=5, y=5, direction=direction, commands="")
        car.move_forward()
        dx, dy = expected_delta
        assert car.position == (5 + dx, 5 + dy)

    def test_intended_next_position_for_forward(self):
        car = Car(name="A", x=1, y=2, direction="N", commands="F")
        assert car.intended_next_position() == (1, 3)

    def test_intended_next_position_for_rotation_is_unchanged(self):
        car = Car(name="A", x=1, y=2, direction="N", commands="L")
        assert car.intended_next_position() == (1, 2)


class TestCollisionState:
    def test_initial_state_not_collided(self):
        car = Car(name="A", x=0, y=0, direction="N", commands="F")
        assert car.is_collided is False
        assert car.is_active is True

    def test_mark_collision(self):
        car = Car(name="A", x=0, y=0, direction="N", commands="F")
        car.mark_collision(other_name="B", step=3, position=(5, 5))
        assert car.is_collided is True
        assert car.collided_with == "B"
        assert car.collided_at_step == 3
        assert car.collided_at_position == (5, 5)
        assert car.is_active is False  # collided cars are not active

    def test_status_line_normal(self):
        car = Car(name="A", x=5, y=4, direction="S", commands="")
        assert car.status_line() == "- A, (5,4) S"

    def test_status_line_collided(self):
        car = Car(name="A", x=1, y=1, direction="N", commands="")
        car.mark_collision("B", 7, (5, 4))
        assert car.status_line() == "- A, collides with B at (5,4) at step 7"

    def test_initial_line_format(self):
        car = Car(name="A", x=1, y=2, direction="N", commands="FFRFFFFRRL")
        assert car.initial_line() == "- A, (1,2) N, FFRFFFFRRL"
