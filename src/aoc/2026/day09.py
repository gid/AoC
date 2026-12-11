"""https://adventofcode.com/2026/day/9"""

from collections import deque

from aoc_utils import get_input_data

actual_input = get_input_data(2026, 9)


example_input = """...#..
......
F...F.
L..7..
......
...#.."""

Xy = tuple[int, int]
Edge = tuple[Xy, Xy]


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

DIRECTIONS = (LEFT, RIGHT, UP, DOWN)

ON_EDGES = {
    VERTICAL_TRACE: (UP, DOWN),
    HORIZONTAL_TRACE: (LEFT, RIGHT),
    TOP_LEFT_TRACE: (DOWN, RIGHT),
    TOP_RIGHT_TRACE: (DOWN, LEFT),
    BOTTOM_LEFT_TRACE: (UP, RIGHT),
    BOTTOM_RIGHT_TRACE: (UP, LEFT),
}

TRACE_FROM_ON_EDGES = {
    frozenset({UP, LEFT}): BOTTOM_RIGHT_TRACE,
    frozenset({UP, RIGHT}): BOTTOM_LEFT_TRACE,
    frozenset({DOWN, LEFT}): TOP_RIGHT_TRACE,
    frozenset({DOWN, RIGHT}): TOP_LEFT_TRACE,
    frozenset({DOWN, UP}): VERTICAL_TRACE,
    frozenset({LEFT, RIGHT}): HORIZONTAL_TRACE,
}

ON = 1
OFF = 0

# Map trace symbols to better ASCII representations for printing
PRINT_REPRESENTATIONS = {
    VERTICAL_TRACE: "|",
    HORIZONTAL_TRACE: "-",
    TOP_LEFT_TRACE: "┌",
    TOP_RIGHT_TRACE: "┐",
    BOTTOM_LEFT_TRACE: "└",
    BOTTOM_RIGHT_TRACE: "┘",
    OBSTRUCTION: "■",
}


def print_grid(
    traces: dict[Xy, str], obstructions: set[Xy], width: int, height: int
) -> None:
    print()
    for y in range(height):
        row = "    "
        for x in range(width):
            if (x, y) in traces:
                row += PRINT_REPRESENTATIONS[traces[(x, y)]]
            elif (x, y) in obstructions:
                row += PRINT_REPRESENTATIONS[OBSTRUCTION]
            else:
                row += DAMAGED_TRACE
        print(row)
    print()


def edge_between(xy: Xy, neighbour: Xy) -> Edge:
    """Edges are stored with their two cells in sorted order, so each has one key."""
    return (xy, neighbour) if xy < neighbour else (neighbour, xy)


def edges_by_state(
    xy: Xy, cell_edges: dict[Xy, list[Edge]], edge_states: dict[Edge, int]
) -> tuple[list[Edge], list[Edge]]:
    """Return the edges of a cell as a tuple containing two lists:
    the first contains edges that are ON; the second contains edges that are undecided (None in edge_states).
    """
    on_edges: list[Edge] = []
    undecided_edges: list[Edge] = []
    for edge in cell_edges[xy]:
        edge_state = edge_states.get(edge)
        if edge_state == ON:
            on_edges.append(edge)
        elif edge_state is None:
            undecided_edges.append(edge)
    return on_edges, undecided_edges


def deduce_traces(
    traces: dict[Xy, str], damaged_traces: set[Xy], connect_fragments: bool = True
) -> dict[Xy, str]:
    """Deduce which edges between neighbouring cells are on the loop based on the fact that
    every cell must have exactly two edges on. Each path fragment is tracked by its two ends.
    By default we set edges on to connect them as early as possible (turned off for part 1).
    """
    cells: set[Xy] = set(traces) | damaged_traces

    # Get all the cell edges between trace cells
    cell_edges: dict[Xy, list[Edge]] = {
        xy: [
            edge_between(xy, neighbour)
            for neighbour in [(xy[0] + dxy[0], xy[1] + dxy[1]) for dxy in DIRECTIONS]
            if neighbour in cells
        ]
        for xy in cells
    }

    edge_states: dict[Edge, int] = {}  # Stores known edge states
    fragment_ends: dict[Xy, Xy] = {}  # End of a path -> its other end
    cells_to_check: deque[Xy] = deque(cells)  # We check every cell at least once
    on_edge_count = 0

    def join_fragments(xy: Xy, neighbour: Xy) -> None:
        """Join two path fragments if possible - only done in part 2"""
        far_end_of_xy = fragment_ends.pop(xy, xy)
        far_end_of_neighbour = fragment_ends.pop(neighbour, neighbour)

        if far_end_of_xy == neighbour:
            # Both cells were ends of the same path - this edge completes the loop
            return

        fragment_ends[far_end_of_xy] = far_end_of_neighbour
        fragment_ends[far_end_of_neighbour] = far_end_of_xy

        # Check the new far ends to see if joining them would close a loop - only allowed if it would be the final edge.
        closing_edge = edge_between(far_end_of_xy, far_end_of_neighbour)
        if (
            closing_edge in cell_edges[far_end_of_xy]
            and closing_edge not in edge_states
            and on_edge_count + 1 != len(cell_edges)
        ):
            set_edge(closing_edge, OFF)

    def set_edge(edge: Edge, state: int) -> None:
        """Set the state of an edge and update related structures"""
        nonlocal on_edge_count
        if edge in edge_states:
            return

        edge_states[edge] = state
        if state == ON:
            on_edge_count += 1
            if connect_fragments:
                join_fragments(*edge)
        cells_to_check.extend(edge)

    # Fix teh edge states fro known traces
    for xy, trace in traces.items():
        exit_directions = ON_EDGES[trace]
        for direction in DIRECTIONS:
            neighbour = (xy[0] + direction[0], xy[1] + direction[1])
            if neighbour not in cells:
                continue
            edge_state = ON if direction in exit_directions else OFF
            set_edge(edge_between(xy, neighbour), edge_state)

    # Apply the two-edges-per-cell rule until nothing more can be forced
    while cells_to_check:
        xy = cells_to_check.popleft()
        on_edges, undecided_edges = edges_by_state(xy, cell_edges, edge_states)

        if len(on_edges) == 2:
            for edge in undecided_edges:
                set_edge(edge, OFF)
        elif len(on_edges) + len(undecided_edges) == 2:
            for edge in undecided_edges:
                set_edge(edge, ON)

    # Convert on edges back to traces
    traces = {}
    for xy in cell_edges:
        on_edges, _ = edges_by_state(xy, cell_edges, edge_states)
        if len(on_edges) != 2:
            continue
        on_directions: set[Xy] = set()
        for on_edge in on_edges:
            neighbour = on_edge[1] if on_edge[0] == xy else on_edge[0]
            on_directions.add((neighbour[0] - xy[0], neighbour[1] - xy[1]))
        traces[xy] = TRACE_FROM_ON_EDGES[frozenset(on_directions)]

    return traces


def compute_print_time(traces: dict[Xy, str]) -> int:
    print_time = 0
    for (x, y), trace in traces.items():
        base_time = BASE_PRINT_TIMES[trace]
        multiplier = 1 + y + (x * 1_000)
        print_time += base_time * multiplier
    return print_time


def solve(inputs: str) -> None:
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

    deduced_traces = deduce_traces(traces, damaged_traces, connect_fragments=False)
    print(f"Part 1: {compute_print_time(deduced_traces)}")

    deduced_traces = deduce_traces(traces, damaged_traces, connect_fragments=True)
    assert len(deduced_traces) == len(traces) + len(damaged_traces), "Loop not complete"
    print(f"Part 2: {compute_print_time(deduced_traces)}\n")

    # print_grid(deduced_traces, obstructions, width=x + 1, height=y + 1)


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
