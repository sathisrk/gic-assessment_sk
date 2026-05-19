"""Tests for the Field class."""

import pytest

from src.field import Field


def test_field_constructs():
    field = Field(width=10, height=10)
    assert field.width == 10
    assert field.height == 10


@pytest.mark.parametrize("w,h", [(0, 10), (10, 0), (-1, 10), (10, -1), (0, 0)])
def test_field_rejects_non_positive_dimensions(w, h):
    with pytest.raises(ValueError):
        Field(width=w, height=h)


class TestContains:
    def setup_method(self):
        self.field = Field(width=10, height=10)

    @pytest.mark.parametrize(
        "x,y",
        [(0, 0), (9, 9), (5, 5), (0, 9), (9, 0)],
    )
    def test_inside_points(self, x, y):
        assert self.field.contains((x, y)) is True

    @pytest.mark.parametrize(
        "x,y",
        [(-1, 0), (0, -1), (10, 0), (0, 10), (10, 10), (-1, -1)],
    )
    def test_outside_points(self, x, y):
        assert self.field.contains((x, y)) is False
