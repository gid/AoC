"""https://adventofcode.com/2026/day/10"""

import heapq
from collections import deque
from math import inf

from aoc_utils import get_input_data

actual_input = get_input_data(2026, 10)


example_input = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""

CRYSTAL = "#"
ROBOT = "@"
SHELTER = "S"

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

DIRECTIONS = [UP, DOWN, LEFT, RIGHT]

Xy = tuple[int, int]


def find_shortest_path(
    robot: Xy, other_robots: list[Xy], crystals: set[Xy], shelters: list[Xy]
) -> list[Xy]:
    """BFS from robot to the nearest shelter. Returns path stepped into (start excluded)."""
    blocked = crystals | set(other_robots)
    targets = set(shelters)
    came_from: dict[Xy, Xy | None] = {robot: None}
    queue = deque([robot])
    while queue:
        pos = queue.popleft()
        if pos in targets:
            path = []
            while pos != robot:
                path.append(pos)
                pos = came_from[pos]
            return path[::-1]
        x, y = pos
        for dx, dy in DIRECTIONS:
            nxt = (x + dx, y + dy)
            if nxt not in blocked and nxt not in came_from:
                came_from[nxt] = pos
                queue.append(nxt)
    raise ValueError(f"No path from robot at {robot}to any shelter")


def _distances_to_shelters(crystals: set[Xy], shelters: list[Xy]) -> dict[Xy, int]:
    """Multi-source BFS: distance from every reachable cell to its nearest shelter."""
    distances = {shelter: 0 for shelter in shelters}
    queue = deque(shelters)
    while queue:
        x, y = xy = queue.popleft()
        for dx, dy in DIRECTIONS:
            next_xy = (x + dx, y + dy)
            if next_xy not in crystals and next_xy not in distances:
                distances[next_xy] = distances[xy] + 1
                queue.append(next_xy)
    return distances


def find_simultaneous_paths(
    robots: list[Xy], crystals: set[Xy], shelters: list[Xy]
) -> int:
    """A* to get all robots into shelters simultaneously"""
    distances = _distances_to_shelters(crystals, shelters)
    if any(robot not in distances for robot in robots):
        raise ValueError("A robot cannot reach any shelter")

    # Heuristic: furthest robot's distance to a shelter
    start = tuple(robots)
    best = {start: 0}
    heap = [(max(distances[p] for p in start), 0, start)]
    while heap:
        _, g, state = heapq.heappop(heap)
        if all(distances[p] == 0 for p in state):
            return g
        if g > best[state]:
            continue
        for dx, dy in DIRECTIONS:
            nxt = tuple(
                p if (q := (p[0] + dx, p[1] + dy)) in crystals else q for p in state
            )
            if nxt != state and g + 1 < best.get(nxt, inf):
                best[nxt] = g + 1
                heapq.heappush(
                    heap, (g + 1 + max(distances[p] for p in nxt), g + 1, nxt)
                )
    raise ValueError("No instruction sequence brings all robots to shelters")


def solve_region(inputs: str, part2: bool = False) -> int:
    crystals = set()
    shelters = list()
    robots = list()
    for y, row in enumerate(inputs.splitlines()):
        for x, c in enumerate(row):
            if c == CRYSTAL:
                crystals.add((x, y))
            elif c == SHELTER:
                shelters.append((x, y))
            elif c == ROBOT:
                robots.append((x, y))

    if part2:
        return find_simultaneous_paths(robots, crystals, shelters)

    steps = 0
    for i, robot in enumerate(robots):
        other_robots = robots[:i] + robots[i + 1 :]
        path = find_shortest_path(robot, other_robots, crystals, shelters)
        steps += len(path)

    return steps


def solve(inputs: str):
    region_inputs = inputs.strip().split("\n\n")

    answer = 1
    for region_input in region_inputs:
        answer *= solve_region(region_input)

    print(f"Part 1: {answer}")

    answer = 1
    for region_input in region_inputs:
        answer *= solve_region(region_input, part2=True)

    print(f"Part 2: {answer}\n")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
