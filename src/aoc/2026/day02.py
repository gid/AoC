"""https://adventofcode.com/2026/day/2"""

from collections import Counter

from aoc_utils import get_input_data

actual_input = get_input_data(2026, 2)


example_input1 = """obbvb"""
example_input2 = """vrvbvg"""

WAYPOINTS = "roygbv"
MAX_DISTANCE_WAYPOINTS = "rvbgyo"
INITIAL_WAYPOINT = "r"

DISTANCES = {color: {} for color in WAYPOINTS}
for color in WAYPOINTS:
    for other_color in WAYPOINTS:
        i = WAYPOINTS.index(color)
        j = (WAYPOINTS * 2).index(other_color, i + 1)
        DISTANCES[color][other_color] = j - i


def solve(part1_instructions: str, part2_instructions: str):
    waypoint = INITIAL_WAYPOINT

    distance = 0
    for next_waypoint in part1_instructions:
        distance += DISTANCES[waypoint][next_waypoint]
        waypoint = next_waypoint

    print(f"Part 1: {distance}")

    waypoint = INITIAL_WAYPOINT
    waypoint_counts = Counter(part2_instructions)
    distance = 0
    for next_waypoint in MAX_DISTANCE_WAYPOINTS:
        while waypoint_counts[next_waypoint] > 0:
            distance += DISTANCES[waypoint][next_waypoint]
            waypoint = next_waypoint
            waypoint_counts[next_waypoint] -= 1

    print(f"Part 2: {distance}\n")


if __name__ == "__main__":
    solve(example_input1, example_input2)
    solve(actual_input, actual_input)
