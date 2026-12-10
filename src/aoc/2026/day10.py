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


def distances_to_shelters(crystals: set[Xy], shelters: list[Xy]) -> dict[Xy, int]:
    """Distance from every reachable cell to its nearest shelter."""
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


def find_shortest_paths(robots: list[Xy], crystals: set[Xy], shelters: list[Xy]) -> int:
    """A* to get all robots into shelters simultaneously.
    The heuristic is the maximum distance of any robot to its nearest shelter.
    """
    distances = distances_to_shelters(crystals, shelters)

    start = tuple(robots)
    best = {start: 0}
    heap = [(max(distances[xy] for xy in start), 0, start)]
    while heap:
        _, g, state = heapq.heappop(heap)
        if all(distances[xy] == 0 for xy in state):
            return g
        if g > best[state]:
            continue
        for dx, dy in DIRECTIONS:
            next_xy = tuple(
                xy if (q := (xy[0] + dx, xy[1] + dy)) in crystals else q for xy in state
            )
            if next_xy != state and g + 1 < best.get(next_xy, inf):
                best[next_xy] = g + 1
                heapq.heappush(
                    heap, (g + 1 + max(distances[xy] for xy in next_xy), g + 1, next_xy)
                )
    raise ValueError("No instruction sequence brings all robots to shelters")


def solve_region(inputs: str, part2: bool = False) -> tuple[int, int]:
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

    part1 = 0
    for robot in robots:
        path_length = find_shortest_paths([robot], crystals, shelters)
        part1 += path_length

    part2 = find_shortest_paths(robots, crystals, shelters)

    return part1, part2


def solve(inputs: str):
    region_inputs = inputs.strip().split("\n\n")

    total1, total2 = 1, 1
    for region_input in region_inputs:
        part1, part2 = solve_region(region_input)
        total1 *= part1
        total2 *= part2

    print(f"Part 1: {total1}")
    print(f"Part 2: {total2}\n")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
