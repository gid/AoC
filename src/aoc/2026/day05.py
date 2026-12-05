"""https://adventofcode.com/2026/day/5"""

from itertools import permutations

from aoc_utils import get_input_data

actual_input = get_input_data(2026, 5)


example_input = """[9] [*9] [/2] [1->9] [oct] [bksp]"""


def press_button(button: str, value: int) -> int:
    assert button.startswith("[") and button.endswith("]")
    button = button[1:-1]
    if button.isdigit():
        return value * 10 + int(button)
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        a, b = button.split("->")
        return int(str(value).replace(a, b))
    if button == "oct":
        return int(oct(int(value))[2:])
    if button == "bksp":
        return value // 10
    raise ValueError(f"Unknown button: {button}")


def solve(inputs: str):
    buttons = inputs.split()
    print(buttons)

    outcomes = set()

    for n_presses in range(4):
        total_buttons = buttons * n_presses
        for combo in permutations(total_buttons, n_presses):
            value = 0
            for button in combo:
                if combo == ("[9]", "[oct]", "[bksp]"):
                    print(
                        f"Processing combo: {combo} - pressing {button} - {value} -> {press_button(button, value)}"
                    )

                value = press_button(button, value)
            outcomes.add(value)

    print(f"Outcomes: {sorted(outcomes)}")
    print(f"Part 1: {sum(outcomes)}")
    print(f"Part 2: {False}\n")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
