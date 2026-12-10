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
ON = 1
OFF = 0

Xy = tuple[int, int]
Edge = tuple[Xy, Xy]


class DeadEnd(Exception):
    pass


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


def edge_between(xy: Xy, neighbour: Xy) -> Edge:
    """Edges are stored with their two cells in sorted order, so each has one key."""
    return (xy, neighbour) if xy < neighbour else (neighbour, xy)


@dataclass
class LoopSolver:
    """Find the single loop through every cell by deciding, for each pair of
    neighbouring cells, whether the edge between them is on the loop.

    Every cell needs exactly two edges on. Each path fragment built so far is
    tracked by its two ends, so edges that would close a loop too early are
    ruled out. All changes go on a trail so a wrong guess can be undone cheaply.
    """

    cell_edges: dict[Xy, list[Edge]]
    # Undecided edges are absent
    edge_states: dict[Edge, int] = field(default_factory=dict)
    # End of a path -> its other end
    fragment_ends: dict[Xy, Xy] = field(default_factory=dict)
    on_edge_count: int = 0
    trail: list[tuple] = field(default_factory=list)
    cells_to_check: deque[Xy] = field(default_factory=deque)
    guess_count: int = 0

    def set_edge(self, edge: Edge, state: int):
        current_state = self.edge_states.get(edge)
        if current_state == state:
            return
        if current_state is not None:
            raise DeadEnd("Edge already decided the other way")

        self.edge_states[edge] = state
        self.trail.append(("edge", edge))
        if state == ON:
            self.on_edge_count += 1
            self.join_fragments(*edge)
        self.cells_to_check.extend(edge)

    def set_fragment_end(self, xy: Xy, other_end: Xy | None):
        self.trail.append(("end", xy, self.fragment_ends.get(xy)))
        if other_end is None:
            self.fragment_ends.pop(xy, None)
        else:
            self.fragment_ends[xy] = other_end

    def join_fragments(self, xy: Xy, neighbour: Xy):
        # A cell with no edges on yet is a fragment on its own
        far_end_of_xy = self.fragment_ends.get(xy, xy)
        far_end_of_neighbour = self.fragment_ends.get(neighbour, neighbour)

        if far_end_of_xy == neighbour:
            # Both cells are ends of the same path, so this edge closes a loop
            if self.on_edge_count != len(self.cell_edges):
                raise DeadEnd("Closed loop prematurely")
            self.set_fragment_end(xy, None)
            self.set_fragment_end(neighbour, None)
            return

        # The joined cells are no longer ends (unless they were on their own)
        self.set_fragment_end(xy, None)
        self.set_fragment_end(neighbour, None)
        self.set_fragment_end(far_end_of_xy, far_end_of_neighbour)
        self.set_fragment_end(far_end_of_neighbour, far_end_of_xy)

        # Joining the new fragment's two ends would close a loop - only allowed
        # if it would be the final edge. (For a single-edge fragment the closing
        # edge is the one just set, so it's already decided.)
        closing_edge = edge_between(far_end_of_xy, far_end_of_neighbour)
        if (
            closing_edge in self.cell_edges[far_end_of_xy]
            and closing_edge not in self.edge_states
            and self.on_edge_count + 1 != len(self.cell_edges)
        ):
            self.set_edge(closing_edge, OFF)

    def edges_by_state(self, xy: Xy) -> tuple[list[Edge], list[Edge]]:
        on_edges = []
        undecided_edges = []
        for edge in self.cell_edges[xy]:
            edge_state = self.edge_states.get(edge)
            if edge_state == ON:
                on_edges.append(edge)
            elif edge_state is None:
                undecided_edges.append(edge)
        return on_edges, undecided_edges

    def propagate(self):
        """Apply the two-edges-per-cell rule until nothing more can be forced."""
        while self.cells_to_check:
            xy = self.cells_to_check.popleft()
            on_edges, undecided_edges = self.edges_by_state(xy)

            if len(on_edges) > 2:
                raise DeadEnd("Cell has more than two edges on")
            if len(on_edges) + len(undecided_edges) < 2:
                raise DeadEnd("Cell has fewer than two possible edges")
            if not undecided_edges:
                continue

            if len(on_edges) == 2:
                for edge in undecided_edges:
                    self.set_edge(edge, OFF)
            elif len(on_edges) + len(undecided_edges) == 2:
                for edge in undecided_edges:
                    self.set_edge(edge, ON)

    def undo_to(self, trail_length: int):
        self.cells_to_check.clear()
        while len(self.trail) > trail_length:
            trail_entry = self.trail.pop()
            if trail_entry[0] == "edge":
                if self.edge_states.pop(trail_entry[1]) == ON:
                    self.on_edge_count -= 1
            else:
                _, xy, previous_other_end = trail_entry
                if previous_other_end is None:
                    self.fragment_ends.pop(xy, None)
                else:
                    self.fragment_ends[xy] = previous_other_end

    def choose_edge_to_guess(self) -> Edge | None:
        """Prefer an undecided edge at a path end with the fewest options."""
        fewest_undecided_edges: list[Edge] = []
        for xy in self.fragment_ends:
            _, undecided_edges = self.edges_by_state(xy)
            if undecided_edges and (
                not fewest_undecided_edges
                or len(undecided_edges) < len(fewest_undecided_edges)
            ):
                fewest_undecided_edges = undecided_edges
                if len(fewest_undecided_edges) == 2:  # Can't do better than this
                    break
        if fewest_undecided_edges:
            return fewest_undecided_edges[0]

        for edges in self.cell_edges.values():
            for edge in edges:
                if edge not in self.edge_states:
                    return edge
        return None

    def try_edge_state(self, edge: Edge, state: int) -> bool:
        trail_length = len(self.trail)
        try:
            self.set_edge(edge, state)
            self.propagate()
            return True
        except DeadEnd:
            self.undo_to(trail_length)
            return False

    def backtrack(self, guesses: list[tuple[int, Edge, int]]):
        """Undo guesses until one can be flipped from ON to OFF."""
        while guesses:
            trail_length, edge, guessed_state = guesses.pop()
            self.undo_to(trail_length)
            if guessed_state == ON and self.try_edge_state(edge, OFF):
                guesses.append((trail_length, edge, OFF))
                return
        raise DeadEnd("No guesses left to try")

    def solve_loop(self):
        self.propagate()

        # Each guess: (trail length before it, edge, state tried)
        guesses: list[tuple[int, Edge, int]] = []
        while (edge := self.choose_edge_to_guess()) is not None:
            self.guess_count += 1
            trail_length = len(self.trail)
            for state in (ON, OFF):
                if self.try_edge_state(edge, state):
                    guesses.append((trail_length, edge, state))
                    break
            else:
                self.backtrack(guesses)

    def traces_from_edges(self) -> dict[Xy, str]:
        traces = {}
        for xy in self.cell_edges:
            on_edges, _ = self.edges_by_state(xy)
            directions = set()
            for edge in on_edges:
                neighbour = edge[1] if edge[0] == xy else edge[0]
                directions.add((neighbour[0] - xy[0], neighbour[1] - xy[1]))
            traces[xy] = DEDUCE_TRACES[frozenset(directions)]
        return traces


def fill_in_traces(traces, damaged_traces, obstructions) -> dict[Xy, str]:
    cells = set(traces) | damaged_traces
    cell_edges = {
        xy: [
            edge_between(xy, neighbour)
            for neighbour in neighbouring_cells(xy)
            if neighbour in cells
        ]
        for xy in cells
    }
    solver = LoopSolver(cell_edges)

    # Known traces fix their exits on and their other sides off
    for xy, trace in traces.items():
        exit_directions = TRACE_DIRECTIONS[trace]
        for direction in (LEFT, RIGHT, UP, DOWN):
            neighbour = (xy[0] + direction[0], xy[1] + direction[1])
            if direction in exit_directions:
                if neighbour not in cells:
                    raise DeadEnd("Trace points at an obstruction")
                solver.set_edge(edge_between(xy, neighbour), ON)
            elif neighbour in cells:
                solver.set_edge(edge_between(xy, neighbour), OFF)

    solver.solve_loop()
    return solver.traces_from_edges()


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

    # print_grid(traces, obstructions, width, height)


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
