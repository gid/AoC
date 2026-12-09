"""https://adventofcode.com/2026/day/9"""

from aoc_utils import get_input_data

actual_input = get_input_data(2026, 9)


example_input = """...#..
......
F...F.
L..7..
......
...#.."""

OBSTRUCTION = "#"
DAMAGED_TRACE = "."
VERTICAL_TRACE = "|"
HORIZONTAL_TRACE = "-"
TOP_LEFT_TRACE = "F"
TOP_RIGHT_TRACE = "7"
BOTTOM_LEFT_TRACE = "L"
BOTTOM_RIGHT_TRACE = "J"

BASE_PRINT_TIMES = {
    VERTICAL_TRACE: 2,
    HORIZONTAL_TRACE: 3,
    TOP_LEFT_TRACE: 5,
    TOP_RIGHT_TRACE: 7,
    BOTTOM_LEFT_TRACE: 11,
    BOTTOM_RIGHT_TRACE: 13,
}

LEFT = (-1, 0)
RIGHT = (1, 0)
UP = (0, -1)
DOWN = (0, 1)

TRACE_OBSTRUCTIONS = {
    LEFT: {TOP_RIGHT_TRACE, BOTTOM_RIGHT_TRACE, VERTICAL_TRACE},
    RIGHT: {TOP_LEFT_TRACE, BOTTOM_LEFT_TRACE, VERTICAL_TRACE},
    UP: {BOTTOM_LEFT_TRACE, BOTTOM_RIGHT_TRACE, HORIZONTAL_TRACE},
    DOWN: {TOP_LEFT_TRACE, TOP_RIGHT_TRACE, HORIZONTAL_TRACE},
}

TRACES_FROM_DEDUCTION = {
    frozenset({UP, LEFT}): BOTTOM_RIGHT_TRACE,
    frozenset({UP, RIGHT}): BOTTOM_LEFT_TRACE,
    frozenset({DOWN, LEFT}): TOP_RIGHT_TRACE,
    frozenset({DOWN, RIGHT}): TOP_LEFT_TRACE,
    frozenset({DOWN, UP}): VERTICAL_TRACE,
    frozenset({LEFT, RIGHT}): HORIZONTAL_TRACE,
}


def solve(inputs: str):
    traces = {}
    damaged_traces = set()
    obstructions = set()
    for y, row in enumerate(inputs.splitlines()):
        for x, c in enumerate(row):
            if c == OBSTRUCTION:
                obstructions.add((x, y))
            elif c == DAMAGED_TRACE:
                damaged_traces.add((x, y))
            else:
                traces[(x, y)] = c

    # Add obstruction border to grid
    width, height = x + 1, y + 1
    for x in range(width):
        obstructions.add((x, -1))
        obstructions.add((x, height))
    for y in range(height):
        obstructions.add((-1, y))
        obstructions.add((width, y))

    while True:
        traces_to_add = dict()
        for x, y in damaged_traces:
            if (x, y) == (1, 0):
                pass
            possible_directions = set()
            known_directions = set()
            for direction in [LEFT, RIGHT, UP, DOWN]:
                dx, dy = direction
                neighbour = (x + dx, y + dy)
                if neighbour in obstructions:
                    continue
                if neighbour in traces:
                    if traces[neighbour] in TRACE_OBSTRUCTIONS[direction]:
                        continue
                    else:
                        known_directions.add(direction)
                possible_directions.add(direction)

            if len(possible_directions) == 1:
                raise ValueError(f"Only one possible direction at {(x, y)}")

            if len(possible_directions) == 2:
                known_directions = possible_directions

            if len(known_directions) == 2:
                traces_to_add[(x, y)] = TRACES_FROM_DEDUCTION[
                    frozenset(known_directions)
                ]
                # deduced_trace = TRACES_FROM_DEDUCTION[frozenset(known_directions)]
                # print(
                #     f"Deduced trace '{deduced_trace}' at {(x, y)} based on known directions {known_directions}"
                # )

        if not traces_to_add:
            break
        damaged_traces -= set(traces_to_add.keys())
        traces.update(traces_to_add)

    # # Print grid
    # for y in range(height):
    #     row = ""
    #     for x in range(width):
    #         if (x, y) in traces:
    #             row += traces[(x, y)]
    #         elif (x, y) in obstructions:
    #             row += OBSTRUCTION
    #         else:
    #             row += DAMAGED_TRACE
    #     print(row)

    # compute print time
    print_time = 0
    for (x, y), trace in traces.items():
        base_time = BASE_PRINT_TIMES[trace]
        multiplier = 1 + y + (x * 1_000)
        print_time += base_time * multiplier
        # print(f"Adding {base_time} * {multiplier} for trace '{trace}' at {(x, y)}")

    print(f"Part 1: {print_time}")
    print(f"Part 2: {False}\n")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
