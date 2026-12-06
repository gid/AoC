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

EXAMPLE_XY_123 = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
ACTUAL_XY_123 = {1: (47, 30), 2: (29, 59), 3: (56, 35)}


def solve(inputs: str, xy_123: dict[int, tuple[int, int]], light_to_check: int):

    connections = defaultdict(set)

    for line in inputs.splitlines():
        a, *bs = line.split("-")
        node = int(a)
        for b in bs[0].split(","):
            other = int(b)
            connections[node].add(other)
            connections[other].add(node)

    grid = dict()
    grid_size = int(len(connections) ** 0.5)

    # Print grid for debugging making sure each node is printed in a 5 character width field
    def print_grid():
        for y in range(grid_size):
            row = ""
            for x in range(grid_size):
                node = None
                for n, xy in grid.items():
                    if xy == (x, y):
                        node = n
                        break
                row += f"{node if node is not None else '.':5}"
            print(row)

    # Find a corner and assign it to origin
    for k, v in connections.items():
        if len(v) == 2:
            corner = k
            grid[corner] = (0, 0)
            break

    # Add top edge to the grid
    last_node = corner
    next_node = list(connections[corner])[0]
    added_nodes = []
    while len(added_nodes) < grid_size - 1:
        added_nodes.append(next_node)
        xy = grid[last_node]
        grid[next_node] = (xy[0] + 1, xy[1])
        last_node = next_node
        next_nodes = connections[last_node] - grid.keys()

        # Get the next new node; it should have 1 existing connection in the grid and less than 4 total connections
        next_nodes = [
            n
            for n in connections[last_node]
            if n not in grid and len(connections[n]) < 4
        ]
        assert (
            len(next_nodes) == 1
        ), f"Expected exactly one next node to the right of {last_node}, got {next_nodes}"
        next_node = next_nodes[0]

    # Crawl down left hand edge adding rows as we go
    last_edge_node = corner
    while True:
        xy = grid[last_edge_node]
        next_edge_xy = (xy[0], xy[1] + 1)
        next_edge_nodes = connections[last_edge_node] - grid.keys()
        if not next_edge_nodes:
            break
        assert (
            len(next_edge_nodes) == 1
        ), f"Expected exactly one next left edge, got {next_edge_nodes}"
        last_edge_node = next_edge_nodes.pop()
        grid[last_edge_node] = next_edge_xy

        # Get the first node to the right of the left edge node; it should be the one with 2 existing connections in the grid
        next_nodes = [
            n
            for n in connections[last_edge_node]
            if n not in grid and len(connections[n] & grid.keys()) == 2
        ]
        assert (
            len(next_nodes) == 1
        ), f"At {last_edge_node}: Expected exactly one next node, got {next_nodes}"
        next_node = next_nodes[0]
        last_node = last_edge_node
        # Fill in the rest of the row to the right
        added_nodes = []
        while len(added_nodes) < grid_size - 1:
            added_nodes.append(next_node)
            xy = grid[last_node]
            new_xy = (xy[0] + 1, xy[1])
            grid[next_node] = new_xy
            if new_xy == (grid_size // 2, grid_size // 2):
                print(f"Part 1: {next_node}")
            last_node = next_node
            next_nodes = connections[last_node] - grid.keys()
            for next_node in next_nodes:
                existing_connections = connections[next_node] & grid.keys()
                if len(existing_connections) == 2:
                    break

    print_grid()

    # Loop over all possible orientations of grid to find the correct alignment
    for flip in range(2):
        for rotation in range(4):
            transformed_grid = dict()
            for node, xy in grid.items():
                new_xy = xy
                if flip:
                    new_xy = (grid_size - 1 - new_xy[0], new_xy[1])
                for _ in range(rotation):
                    new_xy = (grid_size - 1 - new_xy[1], new_xy[0])
                transformed_grid[node] = new_xy

            shift = (
                xy_123[1][0] - transformed_grid[1][0],
                xy_123[1][1] - transformed_grid[1][1],
            )
            transformed_grid = {
                node: (xy[0] + shift[0], xy[1] + shift[1])
                for node, xy in transformed_grid.items()
            }
            if all([transformed_grid[i] == xy_123[i] for i in xy_123]):
                xy = transformed_grid[light_to_check]
                print(f"Part 2: {xy[0]},{xy[1]}\n")
                return


if __name__ == "__main__":
    solve(example_input, EXAMPLE_XY_123, 7)
    solve(actual_input, ACTUAL_XY_123, 2026)
