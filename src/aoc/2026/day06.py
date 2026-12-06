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

EXAMPLE_123 = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
ACTUAL_123 = {1: (47, 30), 2: (29, 59), 3: (56, 35)}


def solve(inputs: str, xy_123: dict[int, tuple[int, int]], light_to_check: int):

    connections = defaultdict(set)

    for line in inputs.splitlines():
        node, connected_nodes = line.split("-")
        for connected_node in connected_nodes.split(","):
            connections[int(node)].add(int(connected_node))
            connections[int(connected_node)].add(int(node))

    grid = dict()
    grid_size = int(len(connections) ** 0.5)

    # Find a corner and assign it to the origin
    for node, neighbours in connections.items():
        if len(neighbours) == 2:
            corner = node
            grid[corner] = (0, 0)
            break

    # Add top edge to the grid by walking along from the corner
    prior_node = corner
    next_node = list(connections[prior_node])[0]
    added_nodes = []
    while len(added_nodes) < grid_size - 1:
        added_nodes.append(next_node)
        grid[next_node] = (grid[prior_node][0] + 1, grid[prior_node][1])
        prior_node = next_node
        # Get the next node; it should have 1 existing connection in the grid and less than 4 total connections
        next_nodes = [
            n
            for n in connections[prior_node]
            if n not in grid and len(connections[n]) < 4
        ]
        assert len(next_nodes) == 1
        next_node = next_nodes[0]

    # Crawl down left hand edge adding rows as we go
    prior_edge_node = corner
    while True:
        next_edge_xy = (grid[prior_edge_node][0], grid[prior_edge_node][1] + 1)
        next_edge_nodes = connections[prior_edge_node] - grid.keys()
        if not next_edge_nodes:  # Reached the end of the left edge
            break
        assert len(next_edge_nodes) == 1
        prior_edge_node = next_edge_nodes.pop()
        grid[prior_edge_node] = next_edge_xy
        # Get the first node to the right of the left edge node; it should be the one with 2 existing connections in the grid
        next_nodes = [
            n
            for n in connections[prior_edge_node]
            if n not in grid and len(connections[n] & grid.keys()) == 2
        ]
        assert len(next_nodes) == 1
        next_node = next_nodes[0]
        prior_node = prior_edge_node

        # Fill in the rest of the row to the right (and check if we've hit the centre node)
        while True:
            new_xy = (grid[prior_node][0] + 1, grid[prior_node][1])
            grid[next_node] = new_xy
            if new_xy == (grid_size // 2, grid_size // 2):
                print(f"Part 1: {next_node}")
            prior_node = next_node
            # Get the next node in the row; it should be the one with 2 existing connections in the grid
            next_nodes = [
                n
                for n in connections[prior_node]
                if n not in grid and len(connections[n] & grid.keys()) == 2
            ]
            if not next_nodes:
                break
            assert len(next_nodes) == 1
            next_node = next_nodes[0]

    # Loop over all possible orientations of grid to find the correct alignment
    for flip in range(2):
        for rotation in range(4):
            # Flip and rotate the grid
            transformed_grid = dict()
            for node, xy in grid.items():
                new_xy = xy
                if flip:
                    new_xy = (grid_size - 1 - new_xy[0], new_xy[1])
                for _ in range(rotation):
                    new_xy = (grid_size - 1 - new_xy[1], new_xy[0])
                transformed_grid[node] = new_xy

            # Shift the grid to align node 1
            xy1, grid_xy1 = xy_123[1], transformed_grid[1]
            shift = (xy1[0] - grid_xy1[0], xy1[1] - grid_xy1[1])
            transformed_grid = {
                node: (xy[0] + shift[0], xy[1] + shift[1])
                for node, xy in transformed_grid.items()
            }

            # Check if other 2 nodes also line up
            if transformed_grid[2] == xy_123[2] and transformed_grid[3] == xy_123[3]:
                xy = transformed_grid[light_to_check]
                print(f"Part 2: {xy[0]},{xy[1]}\n")
                return


if __name__ == "__main__":
    solve(example_input, EXAMPLE_123, 7)
    solve(actual_input, ACTUAL_123, 2026)
