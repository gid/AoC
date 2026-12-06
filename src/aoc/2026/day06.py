"""https://adventofcode.com/2026/day/6"""

from collections import defaultdict
from aoc_utils import get_input_data

actual_input = get_input_data(2026, 6)


example_input = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""

EXAMPLE_LIGHTS123_COORDS = ((11, 20), (10, 22), (12, 22))
EXAMPLE_LIGHT_TO_CHECK = 7

ACTUAL_LIGHTS123_COORDS = ((47, 30), (29, 59), (56, 35))
ACTUAL_LIGHT_TO_CHECK = 2026


def solve(inputs: str, lights123_coords: tuple):

    connections = defaultdict(set)

    for line in inputs.splitlines():
        a, *bs = line.split("-")
        a = int(a)
        for b in bs[0].split(","):
            connections[a].add(int(b))
            connections[int(b)].add(a)

    corners = [k for k, v in connections.items() if len(v) == 2]

    steps_to_take = int(((len(connections) ** 0.5) - 1) // 2)
    corner = corners[0]
    neighbours = connections[corner]
    visited = set([corner])
    while steps_to_take > 0:
        for node in connections:
            if all(n in connections[node] for n in neighbours) and node not in visited:
                visited.add(node)
                neighbours = connections[node] - neighbours
                steps_to_take -= 1
                break

    print(f"Part 1: {node}")
    print(f"Part 2: {False}\n")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
