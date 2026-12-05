"""https://adventofcode.com/2026/day/5"""

from math import sumprod

from itertools import permutations

from aoc_utils import get_input_data

actual_input = get_input_data(2026, 5)


example_input = """[9] [*9] [/2] [1->9] [oct] [bksp]"""


def press_button(button: str, value: int) -> int:
    assert button.startswith("[") and button.endswith("]")
    button = button[1:-1]
    new_value = value
    if button.isdigit():
        new_value = value * 10 + int(button)
    elif button.startswith("*"):
        new_value = value * int(button[1:])
    elif button.startswith("/"):
        new_value = value // int(button[1:])
    elif "->" in button:
        a, b = button.split("->")
        new_value = int(str(value).replace(a, b))
    elif button == "oct":
        new_value = int(oct(int(value))[2:])
    elif button == "bksp":
        new_value = value // 10
    else:
        raise ValueError(f"Unknown button: {button}")
    if new_value > 9999:
        new_value = value
    return new_value


def solve(inputs: str):
    buttons = inputs.split()
    print(buttons)

    outcomes = set()
    additional_outcomes = set([0])
    n_presses = 0
    while additional_outcomes:
        new_outcomes = set()
        for value in additional_outcomes:
            for button in buttons:
                new_outcomes.add(press_button(button, value))
        additional_outcomes = new_outcomes - outcomes
        outcomes |= new_outcomes
        n_presses += 1

        if n_presses == 3:
            print(f"Part 1: {sum(outcomes)}")

    print(f"Part 2: {sum(outcomes)}\n")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
