"""https://adventofcode.com/2026/day/1"""

from collections import Counter
from aoc_utils import get_input_data

actual_input = get_input_data(2026, 1)


example_input = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76"""


def solve(inputs: str):
    values = Counter(map(int, inputs.splitlines()))

    sorted_values = values.most_common()

    part1 = 1
    for value in sorted_values[:3]:
        part1 *= value[0]
    print(f"Part 1: {part1}")

    part2 = 1
    for value in sorted_values[-3:]:
        part2 *= value[0]
    print(f"Part 2: {part2}\n")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
