"""https://adventofcode.com/2026/day/12"""

import heapq
import math
from collections import deque
from typing import cast

from aoc_utils import get_input_data

actual_input = get_input_data(2026, 12)


example_input = """Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##"""

Xy = tuple[int, int]
Direction = tuple[int, int]
DoorPair = tuple[Direction, Direction]
# Where we are in a recursive room: in a cell (a child room), just inside one of its doors
State = tuple[Xy, Direction]
# For each room type and entry door: the doors we can leave by, and how far that is
Crossings = dict[str, dict[Direction, list[tuple[Direction, int]]]]

LEFT = (-1, 0)
RIGHT = (1, 0)
UP = (0, -1)
DOWN = (0, 1)

DIRECTIONS = (LEFT, RIGHT, UP, DOWN)
OPPOSITE = {LEFT: RIGHT, RIGHT: LEFT, UP: DOWN, DOWN: UP}


def parse_grid(grid_input: str) -> dict[Xy, str]:
    return {
        (x, y): char
        for y, line in enumerate(grid_input.splitlines())
        for x, char in enumerate(line)
    }


def door_xy(door: Direction, room_size: int) -> Xy:
    """Doors sit in the middle of each side of the room."""
    middle = room_size // 2
    dx, dy = door
    return (middle + dx * middle, middle + dy * middle)


def mundane_door_distances(
    mundane_room: dict[Xy, str], room_size: int
) -> dict[DoorPair, int]:
    """Steps between each pair of doors, moving up, down, left or right along paths.
    Pairs with no route between them are left out."""
    door_distances: dict[DoorPair, int] = {}
    for entry_door in DIRECTIONS:
        start = door_xy(entry_door, room_size)
        steps_to = {start: 0}
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for dx, dy in DIRECTIONS:
                neighbour = (x + dx, y + dy)
                if mundane_room.get(neighbour) == "." and neighbour not in steps_to:
                    steps_to[neighbour] = steps_to[x, y] + 1
                    queue.append(neighbour)

        for exit_door in DIRECTIONS:
            exit_xy = door_xy(exit_door, room_size)
            if exit_door != entry_door and exit_xy in steps_to:
                door_distances[entry_door, exit_door] = steps_to[exit_xy]

    return door_distances


def crossings_by_door(door_distances: dict[str, dict[DoorPair, int]]) -> Crossings:
    """Regroup door distances so a search can look up the ways out of a room from the door it is at."""
    crossings: Crossings = {}
    for room_name, distances in door_distances.items():
        crossings[room_name] = {door: [] for door in DIRECTIONS}
        for (entry_door, exit_door), distance in distances.items():
            crossings[room_name][entry_door].append((exit_door, distance))
    return crossings


def recursive_door_distances(
    recursive_room: dict[Xy, str], room_size: int, crossings: Crossings
) -> dict[DoorPair, int]:
    """Shortest distances between the doors of a recursive room, using Dijkstra.

    Each cell is itself a child room, so we can either cross the child room to another of its doors
    (cost from the level below), or step out of the door into the neighbouring child room (cost 1).
    """
    door_states: dict[Direction, State] = {
        door: (door_xy(door, room_size), door) for door in DIRECTIONS
    }

    door_distances: dict[DoorPair, int] = {}
    # Distances are the same in both directions, so searching from the first three doors finds every pair
    for entry_index, entry_door in enumerate(DIRECTIONS[:-1]):
        start, exits_to_find = door_states[entry_door], {}
        for exit_door in DIRECTIONS[entry_index + 1 :]:
            exits_to_find[door_states[exit_door]] = exit_door

        best_distances: dict[State, int] = {start: 0}
        queue: list[tuple[int, State]] = [(0, start)]
        while queue and exits_to_find:
            distance, state = heapq.heappop(queue)
            if distance > best_distances[state]:
                continue  # Already reached this state by a shorter route

            if state in exits_to_find:
                exit_door = exits_to_find.pop(state)
                door_distances[entry_door, exit_door] = distance
                door_distances[exit_door, entry_door] = distance

            xy, door = state
            next_moves: list[tuple[State, int]] = [
                ((xy, other_door), crossing_distance)
                for other_door, crossing_distance in crossings[recursive_room[xy]][door]
            ]
            dx, dy = door
            neighbour_xy = (xy[0] + dx, xy[1] + dy)
            if neighbour_xy in recursive_room:
                next_moves.append(((neighbour_xy, OPPOSITE[door]), 1))

            for next_state, move_distance in next_moves:
                next_distance = distance + move_distance
                if next_distance < best_distances.get(next_state, cast(int, math.inf)):
                    best_distances[next_state] = next_distance
                    heapq.heappush(queue, (next_distance, next_state))

    return door_distances


def solve(inputs: str):

    recursive_rooms: dict[str, dict[Xy, str]] = {}
    mundane_rooms: dict[str, dict[Xy, str]] = {}

    for room_input in inputs.strip().split("\n\n\n"):
        room_type, recursive_input, mundane_input = room_input.split("\n\n")
        room_name = room_type.split('"')[1]
        recursive_rooms[room_name] = parse_grid(recursive_input)
        mundane_rooms[room_name] = parse_grid(mundane_input)

    # Every room is the same square room_size, whether recursive or mundane
    room_size = len(recursive_input.splitlines())

    door_distances = {
        room_name: mundane_door_distances(mundane_room, room_size)
        for room_name, mundane_room in mundane_rooms.items()
    }

    # In general, a recursive room can't be solved without fully expanding the grid. But the input
    # is designed so recursive rooms, like mundane ones, only have working doors in the middle of
    # each side, so each level can be solved from the door distances of the level below.
    for _ in range(9):
        crossings = crossings_by_door(door_distances)
        door_distances = {
            room_name: recursive_door_distances(recursive_room, room_size, crossings)
            for room_name, recursive_room in recursive_rooms.items()
        }

    print(f"Part 1: {door_distances['T'][LEFT, RIGHT]}")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
