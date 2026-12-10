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
    LEFT: (TOP_RIGHT_TRACE, BOTTOM_RIGHT_TRACE, VERTICAL_TRACE),
    RIGHT: (TOP_LEFT_TRACE, BOTTOM_LEFT_TRACE, VERTICAL_TRACE),
    UP: (BOTTOM_LEFT_TRACE, BOTTOM_RIGHT_TRACE, HORIZONTAL_TRACE),
    DOWN: (TOP_LEFT_TRACE, TOP_RIGHT_TRACE, HORIZONTAL_TRACE),
}

TRACE_DIRECTIONS = {
    VERTICAL_TRACE: (UP, DOWN),
    HORIZONTAL_TRACE: (LEFT, RIGHT),
    TOP_LEFT_TRACE: (DOWN, RIGHT),
    TOP_RIGHT_TRACE: (DOWN, LEFT),
    BOTTOM_LEFT_TRACE: (UP, RIGHT),
    BOTTOM_RIGHT_TRACE: (UP, LEFT),
}

DEDUCE_TRACES = {
    frozenset({UP, LEFT}): BOTTOM_RIGHT_TRACE,
    frozenset({UP, RIGHT}): BOTTOM_LEFT_TRACE,
    frozenset({DOWN, LEFT}): TOP_RIGHT_TRACE,
    frozenset({DOWN, RIGHT}): TOP_LEFT_TRACE,
    frozenset({DOWN, UP}): VERTICAL_TRACE,
    frozenset({LEFT, RIGHT}): HORIZONTAL_TRACE,
}

CANDIDATE_TRACES = {
    LEFT: (TOP_LEFT_TRACE, BOTTOM_LEFT_TRACE, HORIZONTAL_TRACE),
    RIGHT: (TOP_RIGHT_TRACE, BOTTOM_RIGHT_TRACE, HORIZONTAL_TRACE),
    UP: (TOP_RIGHT_TRACE, TOP_LEFT_TRACE, VERTICAL_TRACE),
    DOWN: (BOTTOM_LEFT_TRACE, BOTTOM_RIGHT_TRACE, VERTICAL_TRACE),
}

Xy = tuple[int, int]


class DeadEnd(Exception):
    pass


def print_grid(traces, obstructions, width=6, height=6):
    print()
    for y in range(height):
        row = "    "
        for x in range(width):
            if (x, y) in traces:
                row += traces[(x, y)]
            elif (x, y) in obstructions:
                row += OBSTRUCTION
            else:
                row += DAMAGED_TRACE
        print(row)
    print()


def known_directions(xy: Xy, traces) -> set[Xy]:
    known_directions = set()
    for direction in [LEFT, RIGHT, UP, DOWN]:
        neighbour = (xy[0] + direction[0], xy[1] + direction[1])
        if neighbour in traces:
            if traces[neighbour] not in TRACE_OBSTRUCTIONS[direction]:
                known_directions.add(direction)
    return known_directions


def unknown_directions(xy: Xy, traces, obstructions) -> set[Xy]:
    unknown_directions = set()
    for direction in {LEFT, RIGHT, UP, DOWN}:
        neighbour = (xy[0] + direction[0], xy[1] + direction[1])
        if neighbour not in obstructions and neighbour not in traces:
            unknown_directions.add(direction)
    return unknown_directions


def deduce_traces(traces, damaged_traces, obstructions):
    while True:
        traces_to_add = dict()
        for xy in damaged_traces:
            known = known_directions(xy, traces)
            if len(known) == 2:
                traces_to_add[xy] = DEDUCE_TRACES[frozenset(known)]
                continue

            unknown = unknown_directions(xy, traces, obstructions)
            possible_directions = frozenset(unknown | known)
            if len(possible_directions) == 2:
                traces_to_add[xy] = DEDUCE_TRACES[frozenset(possible_directions)]

        if not traces_to_add:
            break

        traces.update(traces_to_add)
        damaged_traces -= set(traces_to_add.keys())


def extend_loop_to_end(loop: list[Xy], step_to_next: Xy, next_xy: Xy, traces):
    while next_xy in traces:
        if traces[next_xy] in TRACE_OBSTRUCTIONS[step_to_next]:
            raise DeadEnd("Encountered obstruction while extending loop")
        loop.append(next_xy)
        current_xy = next_xy
        next_xy = next_xy
        for step_to_next in TRACE_DIRECTIONS[traces[current_xy]]:
            candidate_xy = (
                current_xy[0] + step_to_next[0],
                current_xy[1] + step_to_next[1],
            )
            if candidate_xy not in loop:
                next_xy = candidate_xy
                break


def fill_in_traces(traces, damaged_traces, obstructions) -> dict[Xy, str]:

    # Start at any trace
    initial_xy = (0, 0)
    if initial_xy in obstructions:
        initial_xy = next(iter(traces))

    initial_directions = TRACE_DIRECTIONS[traces[initial_xy]]

    loop: list[Xy] = [initial_xy]

    # Walk one way to end (doesn't matter which)
    next_step = initial_directions[0]
    next_xy = (initial_xy[0] + next_step[0], initial_xy[1] + next_step[1])
    extend_loop_to_end(loop, next_step, next_xy, traces)

    # Walk the other way to find the start of the loop
    loop = loop[::-1]
    next_step = initial_directions[1]
    next_xy = (initial_xy[0] + next_step[0], initial_xy[1] + next_step[1])
    extend_loop_to_end(loop, next_step, next_xy, traces)

    traces = extend_loop_from_end(loop, traces, damaged_traces, obstructions)
    assert traces is not None
    return traces


def extend_loop_from_end(loop, traces, damaged_traces, obstructions) -> dict[Xy, str]:

    loop_end = loop[-1]

    for next_step in TRACE_DIRECTIONS[traces[loop_end]]:
        next_xy = (loop_end[0] + next_step[0], loop_end[1] + next_step[1])
        if next_xy == loop[-2]:
            continue
        else:
            break

    # Check for success
    if next_xy == loop[0]:
        if damaged_traces:
            raise DeadEnd("Closed loop prematurely")  # Closed the loop prematurely
        return traces

    if next_xy in loop:
        raise DeadEnd("Hit the loop... dead end")  # Hit the loop... dead end

    if next_xy in obstructions:
        raise DeadEnd(
            "Hit an obstruction... dead end"
        )  # Hit an obstruction... dead end

    # Try and extend if we've reached an existing trace
    if next_xy in traces:
        if traces[next_xy] not in CANDIDATE_TRACES[next_step]:
            raise DeadEnd(
                "Existing trace is a dead end"
            )  # Existing trace is a dead end

        # Extend loop to new end
        new_loop = loop.copy()
        extend_loop_to_end(new_loop, next_step, next_xy, traces)
        print(
            f"Loop length: {len(new_loop)}   Damaged remaining: {len(damaged_traces)}"
        )
        print_grid(traces, obstructions)
        try:
            return extend_loop_from_end(new_loop, traces, damaged_traces, obstructions)
        except DeadEnd:
            pass

    # Otherwise try out all the candidate traces if we're at a damaged trace
    for next_trace in CANDIDATE_TRACES[next_step]:
        new_traces = traces.copy()
        new_traces[next_xy] = next_trace
        new_damaged_traces = damaged_traces.copy()
        new_damaged_traces.remove(next_xy)
        new_loop = loop.copy()
        new_loop.append(next_xy)
        print(
            f"Loop length: {len(new_loop)}   Damaged remaining: {len(new_damaged_traces)}"
        )
        print_grid(new_traces, obstructions)
        try:
            return extend_loop_from_end(
                new_loop, new_traces, new_damaged_traces, obstructions
            )
        except DeadEnd:
            pass

    raise DeadEnd("No candidate traces worked")  # No candidate traces worked


def solve(inputs: str):
    traces: dict[Xy, str] = {}
    damaged_traces: set[Xy] = set()
    obstructions: set[Xy] = set()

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

    def compute_print_time(traces):
        print_time = 0
        for (x, y), trace in traces.items():
            base_time = BASE_PRINT_TIMES[trace]
            multiplier = 1 + y + (x * 1_000)
            print_time += base_time * multiplier
        return print_time

    deduce_traces(traces, damaged_traces, obstructions)
    print(f"Part 1: {compute_print_time(traces)}")

    traces = fill_in_traces(traces, damaged_traces, obstructions)
    print(f"Part 2: {compute_print_time(traces)}\n")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
