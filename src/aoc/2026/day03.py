"""https://adventofcode.com/2026/day/3"""

from aoc_utils import get_input_data

actual_input = get_input_data(2026, 3)


example_input = """..#....
....#..
.#....#
...#...
#....#.
..#....
....#.."""


def solve(inputs: str):
    trees = set()
    for y, row in enumerate(inputs.splitlines()):
        for x, c in enumerate(row):
            if c == "#":
                trees.add((x, y))

    squares_part1 = set()
    squares_part2 = set()
    for tree in trees:
        for second_tree in trees:
            if tree == second_tree:
                continue
            delta_x = second_tree[0] - tree[0]
            delta_y = second_tree[1] - tree[1]
            third_tree = (tree[0] - delta_y, tree[1] + delta_x)
            fourth_tree = (second_tree[0] - delta_y, second_tree[1] + delta_x)
            if third_tree in trees and fourth_tree in trees:
                if delta_x == 0:
                    squares_part1.add(
                        frozenset([tree, second_tree, third_tree, fourth_tree])
                    )
                squares_part2.add(
                    frozenset([tree, second_tree, third_tree, fourth_tree])
                )

    print(f"Part 1: {len(squares_part1)}")
    print(f"Part 2: {len(squares_part2)}")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
