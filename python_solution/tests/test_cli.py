"""Tests for the CLI driver.
"""

from src.cli import CLI


class FakeIO:
    """Tiny helper that lets us script a session."""

    def __init__(self, inputs):
        self._inputs = list(inputs)
        self.outputs = []

    def input(self, prompt=""):  # signature matches builtin input
        if prompt:
            self.outputs.append(prompt.rstrip("\n"))
        if not self._inputs:
            raise AssertionError(
                f"Ran out of scripted input. Outputs so far:\n"
                + "\n".join(self.outputs)
            )
        return self._inputs.pop(0)

    def print(self, msg):
        self.outputs.append(msg)

    @property
    def joined_output(self) -> str:
        return "\n".join(self.outputs)


def test_cli_runs_scenario_one_single_car():
    """Walk through the exact scenario 1 transcript from the spec."""
    io = FakeIO([
        "10 10",        # field
        "1",            # add a car
        "A",            # name
        "1 2 N",        # position
        "FFRFFFFRRL",   # commands
        "2",            # run simulation
        "2",            # exit
    ])
    CLI(input_fn=io.input, print_fn=io.print).run()

    out = io.joined_output
    assert "You have created a field of 10 x 10." in out
    assert "- A, (1,2) N, FFRFFFFRRL" in out
    assert "After simulation, the result is:" in out
    assert "- A, (5,4) S" in out
    assert "Thank you for running the simulation. Goodbye!" in out


def test_cli_runs_scenario_two_collision():
    io = FakeIO([
        "10 10",
        "1",
        "A",
        "1 2 N",
        "FFRFFFFRRL",
        "1",
        "B",
        "7 8 W",
        "FFLFFFFFFF",
        "2",
        "2",
    ])
    CLI(input_fn=io.input, print_fn=io.print).run()

    out = io.joined_output
    assert "- A, collides with B at (5,4) at step 7" in out
    assert "- B, collides with A at (5,4) at step 7" in out


def test_cli_start_over_then_exit():
    io = FakeIO([
        "5 5", "2",      
        "1",             
        "5 5", "2",      
        "2",             
    ])
    CLI(input_fn=io.input, print_fn=io.print).run()
    out = io.joined_output
    # 'Welcome' should appear twice (initial + start over).
    assert out.count("Welcome to Auto Driving Car Simulation!") == 2


def test_cli_handles_bad_field_then_recovers():
    io = FakeIO([
        "abc",           
        "10",            
        "10 10",         
        "2",             
        "2",             
    ])
    CLI(input_fn=io.input, print_fn=io.print).run()
    out = io.joined_output
    assert "You have created a field of 10 x 10." in out


def test_cli_handles_bad_position_then_recovers():
    io = FakeIO([
        "10 10", "1", "A",
        "1 2 X",         
        "1 2 N",         
        "FF",            
        "2", "2",
    ])
    CLI(input_fn=io.input, print_fn=io.print).run()
    out = io.joined_output
    assert "- A, (1,4) N" in out
