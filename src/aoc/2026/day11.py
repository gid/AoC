"""https://adventofcode.com/2026/day/11"""

import math

from typing import cast

from aoc_utils import get_input_data

actual_input = get_input_data(2026, 11)


example_input = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""

ADD = "+"
MINUS = "-"
GREATER_THAN = ">"
LESS_THAN = "<"

INFINITY = cast(int, math.inf)


def _merge_ranges(ranges: list[tuple[int, int]]):
    merged_ranges = []
    for low, high in sorted(ranges):
        if not merged_ranges or merged_ranges[-1][1] < low - 1:
            merged_ranges.append((low, high))
        else:
            merged_ranges[-1] = (
                merged_ranges[-1][0],
                max(merged_ranges[-1][1], high),
            )
    return merged_ranges


def solve(inputs: str):

    instructions = []
    for line in inputs.splitlines():
        tokens = line.split(" ")
        op = ADD if tokens[3] == "+" else MINUS
        x_pos = 4 if op == ADD else 2
        x = int(tokens[x_pos])
        condition, cv = "", 0
        if " if " in line:
            condition = tokens[7]
            cv = int(tokens[8])
        instructions.append((op, x, condition, cv))

    acc = 2026
    for op, x, condition, cv in instructions:
        if condition == GREATER_THAN and acc <= cv:
            continue
        if condition == LESS_THAN and acc >= cv:
            continue
        acc = acc + x if op == ADD else x - acc

    print(f"Part 1: {acc}")

    ranges = [(2026, 2026)]
    for op, x, condition, cv in reversed(instructions):

        low_cv, high_cv = -INFINITY, INFINITY
        if condition == LESS_THAN:
            high_cv = cv - 1
        elif condition == GREATER_THAN:
            low_cv = cv + 1

        new_ranges = []
        for low, high in ranges:
            prior_low, prior_high = (
                (low - x, high - x) if op == ADD else (x - high, x - low)
            )
            if max(prior_low, low_cv) <= min(prior_high, high_cv):
                new_ranges.append((max(prior_low, low_cv), min(prior_high, high_cv)))
            if condition == LESS_THAN and max(low, cv) <= high:
                new_ranges.append((max(low, cv), high))
            if condition == GREATER_THAN and low <= min(high, cv):
                new_ranges.append((low, min(high, cv)))

        ranges = _merge_ranges(new_ranges)

    print(f"Part 2: {sum(high - low + 1 for low, high in ranges)}")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
