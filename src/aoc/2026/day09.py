"""https://adventofcode.com/2026/day/9"""

from collections import deque
from dataclasses import dataclass, field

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

# Map trace symbols to better ASCII representations for printing
PRINT_REPRESENTATIONS = {
    VERTICAL_TRACE: "|",
    HORIZONTAL_TRACE: "-",
    TOP_LEFT_TRACE: "┌",
    TOP_RIGHT_TRACE: "┐",
    BOTTOM_LEFT_TRACE: "└",
    BOTTOM_RIGHT_TRACE: "┘",
}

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


@dataclass
class ChoicePoint:
    """A damaged cell where we guessed a trace, plus what we need to undo the guess."""

    choice_xy: Xy
    remaining_candidate_traces: list[str]
    loop_length_before_choice: int
    deduced_cells: list[Xy] = field(default_factory=list)


def print_grid(traces, obstructions, width=6, height=6):
    print()
    for y in range(height):
        row = "    "
        for x in range(width):
            if (x, y) in traces:
                row += PRINT_REPRESENTATIONS[traces[(x, y)]]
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


def neighbouring_cells(xy: Xy) -> list[Xy]:
    return [
        (xy[0] + direction[0], xy[1] + direction[1])
        for direction in (LEFT, RIGHT, UP, DOWN)
    ]


def remove_traces(cells_to_remove, traces, damaged_traces):
    """Undo trace placements, returning the cells to the damaged pool."""
    for xy in cells_to_remove:
        del traces[xy]
        damaged_traces.add(xy)


def deduce_traces(
    traces, damaged_traces, obstructions, cells_to_check=None
) -> list[Xy]:
    """Fill in damaged traces that can only be one shape, in place.

    Works from a queue: when a cell is deduced, its damaged neighbours are rechecked.
    Returns the deduced cells so the caller can undo them. Raises DeadEnd (after
    undoing its own changes) if any cell is left with no valid shape.
    """
    if cells_to_check is None:
        cells_to_check = damaged_traces

    cells_queue = deque(cells_to_check)
    queued_cells = set(cells_queue)
    deduced_cells: list[Xy] = []

    try:
        while cells_queue:
            xy = cells_queue.popleft()
            queued_cells.discard(xy)
            if xy not in damaged_traces:
                continue

            known = known_directions(xy, traces)
            if len(known) > 2:
                raise DeadEnd("Too many traces point at this cell")

            unknown = unknown_directions(xy, traces, obstructions)
            possible_directions = frozenset(unknown | known)
            if len(possible_directions) < 2:
                raise DeadEnd("Cell has fewer than two possible exits")

            if len(known) == 2:
                deduced_trace = DEDUCE_TRACES[frozenset(known)]
            elif len(possible_directions) == 2:
                deduced_trace = DEDUCE_TRACES[possible_directions]
            else:
                continue

            traces[xy] = deduced_trace
            damaged_traces.remove(xy)
            deduced_cells.append(xy)

            for neighbour in neighbouring_cells(xy):
                if neighbour in damaged_traces and neighbour not in queued_cells:
                    cells_queue.append(neighbour)
                    queued_cells.add(neighbour)
    except DeadEnd:
        remove_traces(deduced_cells, traces, damaged_traces)
        raise

    return deduced_cells


def trace_fits(xy: Xy, trace: str, traces, obstructions) -> bool:
    """Check a candidate trace agrees with its already-known neighbours."""
    trace_directions = TRACE_DIRECTIONS[trace]

    # Every neighbour pointing at this cell must be connected to
    if not known_directions(xy, traces) <= set(trace_directions):
        return False

    # Every exit must lead somewhere that can connect back
    for direction in trace_directions:
        neighbour = (xy[0] + direction[0], xy[1] + direction[1])
        if neighbour in obstructions:
            return False
        if neighbour in traces and traces[neighbour] not in CANDIDATE_TRACES[direction]:
            return False
    return True


def extend_loop_to_end(loop: list[Xy], loop_cells: set[Xy], next_xy: Xy, traces):
    while next_xy in traces:
        loop.append(next_xy)
        loop_cells.add(next_xy)
        current_xy = next_xy
        for step_to_next in TRACE_DIRECTIONS[traces[current_xy]]:
            candidate_xy = (
                current_xy[0] + step_to_next[0],
                current_xy[1] + step_to_next[1],
            )
            if candidate_xy not in loop_cells:
                next_xy = candidate_xy
                break
        if next_xy == current_xy:
            # Deduced traces can lead straight back to the start - leave the
            # success check to the caller
            exits = [
                (current_xy[0] + step[0], current_xy[1] + step[1])
                for step in TRACE_DIRECTIONS[traces[current_xy]]
            ]
            if loop[0] in exits and len(loop) > 2:
                return
            raise DeadEnd("Loop doubled back on itself")


def fill_in_traces(traces, damaged_traces, obstructions) -> dict[Xy, str]:

    # Start at any trace
    initial_xy = (0, 0)
    if initial_xy not in traces:
        initial_xy = next(iter(traces))

    initial_directions = TRACE_DIRECTIONS[traces[initial_xy]]

    loop: list[Xy] = [initial_xy]
    loop_cells: set[Xy] = {initial_xy}

    # Walk one way to end (doesn't matter which)
    next_step = initial_directions[0]
    next_xy = (initial_xy[0] + next_step[0], initial_xy[1] + next_step[1])
    extend_loop_to_end(loop, loop_cells, next_xy, traces)

    # Walk the other way to find the start of the loop
    loop = loop[::-1]
    next_step = initial_directions[1]
    next_xy = (initial_xy[0] + next_step[0], initial_xy[1] + next_step[1])
    extend_loop_to_end(loop, loop_cells, next_xy, traces)

    return extend_loop_from_end(loop, loop_cells, traces, damaged_traces, obstructions)


def undo_choice(choice: ChoicePoint, loop, loop_cells, traces, damaged_traces):
    """Rewind the loop and traces to just before this choice was made."""
    while len(loop) > choice.loop_length_before_choice:
        loop_cells.discard(loop.pop())
    remove_traces(choice.deduced_cells, traces, damaged_traces)
    choice.deduced_cells = []
    if choice.choice_xy in traces:
        remove_traces([choice.choice_xy], traces, damaged_traces)


def try_next_candidate(
    choice: ChoicePoint, loop, loop_cells, traces, damaged_traces, obstructions
) -> bool:
    """Place the next workable candidate trace at the choice cell, if any remain."""
    choice_xy = choice.choice_xy
    while choice.remaining_candidate_traces:
        candidate_trace = choice.remaining_candidate_traces.pop(0)
        if not trace_fits(choice_xy, candidate_trace, traces, obstructions):
            continue

        traces[choice_xy] = candidate_trace
        damaged_traces.remove(choice_xy)

        # Look ahead: force any neighbours this placement pins down
        damaged_neighbours = [
            neighbour
            for neighbour in neighbouring_cells(choice_xy)
            if neighbour in damaged_traces
        ]
        try:
            choice.deduced_cells = deduce_traces(
                traces, damaged_traces, obstructions, damaged_neighbours
            )
        except DeadEnd:
            remove_traces([choice_xy], traces, damaged_traces)
            continue

        loop.append(choice_xy)
        loop_cells.add(choice_xy)
        return True

    return False


def extend_loop_one_step(
    choice_stack: list[ChoicePoint],
    loop,
    loop_cells,
    traces,
    damaged_traces,
    obstructions,
) -> bool:
    """Extend the loop from its end. Returns True once the loop is complete."""

    loop_end = loop[-1]

    for next_step in TRACE_DIRECTIONS[traces[loop_end]]:
        next_xy = (loop_end[0] + next_step[0], loop_end[1] + next_step[1])
        if next_xy == loop[-2]:
            continue
        else:
            break

    # Check for success
    if next_xy == loop[0]:
        if len(loop) != len(traces):
            raise DeadEnd("Closed loop prematurely")
        return True

    if next_xy in loop_cells:
        raise DeadEnd("Hit the loop... dead end")

    if next_xy in obstructions:
        raise DeadEnd("Hit an obstruction... dead end")

    # Follow an existing trace - no choice to make
    if next_xy in traces:
        if traces[next_xy] not in CANDIDATE_TRACES[next_step]:
            raise DeadEnd("Existing trace is a dead end")
        extend_loop_to_end(loop, loop_cells, next_xy, traces)
        return False

    # Otherwise we're at a damaged trace, so make a choice
    choice = ChoicePoint(
        choice_xy=next_xy,
        remaining_candidate_traces=list(CANDIDATE_TRACES[next_step]),
        loop_length_before_choice=len(loop),
    )
    choice_stack.append(choice)
    if not try_next_candidate(
        choice, loop, loop_cells, traces, damaged_traces, obstructions
    ):
        raise DeadEnd("No candidate traces worked")
    return False


def extend_loop_from_end(
    loop, loop_cells, traces, damaged_traces, obstructions
) -> dict[Xy, str]:
    """Depth-first search over damaged cells, using an explicit stack of choices.

    Traces, loop and damaged cells are mutated in place and rewound on backtrack,
    rather than copied at every step.
    """
    choice_stack: list[ChoicePoint] = []

    while True:
        try:
            if extend_loop_one_step(
                choice_stack, loop, loop_cells, traces, damaged_traces, obstructions
            ):
                return traces
        except DeadEnd:
            # Backtrack to the most recent choice that still has candidates left
            while choice_stack:
                latest_choice = choice_stack[-1]
                undo_choice(latest_choice, loop, loop_cells, traces, damaged_traces)
                if try_next_candidate(
                    latest_choice,
                    loop,
                    loop_cells,
                    traces,
                    damaged_traces,
                    obstructions,
                ):
                    break
                choice_stack.pop()
            else:
                raise DeadEnd("No candidate traces worked")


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
