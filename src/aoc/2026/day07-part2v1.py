"""https://adventofcode.com/2026/day/7"""

from collections import defaultdict, deque
from dataclasses import dataclass

from aoc_utils import get_input_data

actual_input = get_input_data(2026, 7)


example_input = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""

# Instruction types (numbered so they can be sorted)
EQUIVALENT_TO = "1-equivalent to"
OFFSET = "2-offset"
BETWEEN = "3-between"
EXTENDS = "4-extends"


@dataclass(frozen=True, order=True)
class Instruction:
    instruction_type: str
    other: str | None = None
    offset: tuple[int, int] = (0, 0)
    dependents: tuple[str, str] | None = None


locations: dict[str, tuple[int, int]] = dict()
instructions = defaultdict(set)

debug = False


def resolve_location(
    subject: str,
    # to_visit: deque[] | None = None,
    visited: set[str] | None = None,
) -> tuple[int, int] | None:

    # if to_visit is None:
    #     to_visit = deque([])
    if visited is None:
        visited = set()

    if subject in locations:
        if debug:
            print(f"Found {subject} at {locations[subject]}")
        return locations[subject]

    if subject in visited:
        return None

    if debug:
        print(f"Getting location for {subject}")  #   (to visit: {to_visit})")

    visited.add(subject)
    for instruction in sorted(instructions[subject]):
        if debug:
            print(f"    ...trying {instruction}")

        result = handle_instruction(
            subject, instruction, visited=visited
        )  # , to_visit=to_visit)
        if result is not None:
            locations[subject] = result
            return result

    return None


def handle_instruction(
    subject: str, instruction: Instruction, visited: set[str]
):  # , to_visit: deque[str]):
    if instruction.instruction_type == EQUIVALENT_TO:
        assert instruction.other is not None
        xy = resolve_location(
            instruction.other, visited=visited
        )  # , to_visit=to_visit)
        if xy is not None:
            locations[subject] = xy
            if debug:
                print(f"    ...resolved {subject} using EQUIVALENT")
            return locations[subject]

    if instruction.instruction_type == OFFSET:
        assert instruction.other is not None
        xy = resolve_location(
            instruction.other, visited=visited
        )  # , to_visit=to_visit)
        if xy is not None:
            locations[subject] = (
                xy[0] + instruction.offset[0],
                xy[1] + instruction.offset[1],
            )
            if debug:
                print(f"    ...resolved {subject} using OFFSET")
            return locations[subject]

    if instruction.instruction_type == BETWEEN:
        dependents = instruction.dependents
        assert dependents is not None
        xy1 = resolve_location(dependents[0], visited=visited)
        xy2 = resolve_location(dependents[1], visited=visited)
        if xy1 is not None and xy2 is not None:
            locations[subject] = ((xy1[0] + xy2[0]) // 2, (xy1[1] + xy2[1]) // 2)
            if debug:
                print(f"    ...resolved {subject} using BETWEEN")
            return locations[subject]

    if instruction.instruction_type == EXTENDS:
        dependents = instruction.dependents
        assert dependents is not None
        xy1 = resolve_location(dependents[0], visited=visited)
        xy2 = resolve_location(dependents[1], visited=visited)
        if xy1 is not None and xy2 is not None:
            dx, dy = xy2[0] - xy1[0], xy2[1] - xy1[1]
            locations[subject] = (xy2[0] + dx, xy2[1] + dy)
            if debug:
                print(f"    ...resolved {subject} using EXTENDS")
            return locations[subject]

    return None


def solve(inputs: str, do_part2=True):

    # Empty global dictionaries
    instructions.clear()
    locations.clear()

    between_instructions = defaultdict(list)

    for line in inputs.splitlines():
        tokens = line.split()
        subject = tokens[0]
        if " is at " in line:
            xy = tokens[-1].split(",")
            locations[subject] = (int(xy[0]), int(xy[1]))
        elif " from " in line:
            xy = tokens[2].split(",")
            offset = (int(xy[0]), int(xy[1]))
            neg_offset = (-offset[0], -offset[1])
            other = tokens[-1]
            instructions[subject].add(
                Instruction(instruction_type=OFFSET, offset=offset, other=other)
            )
            instructions[other].add(
                Instruction(instruction_type=OFFSET, offset=neg_offset, other=subject)
            )
        elif " between " in line:
            dependent1, dependent2 = tokens[3], tokens[5]
            dependents = (dependent1, dependent2)
            if dependent1 < dependent2:
                dependents = (dependent2, dependent1)
            between_instructions[dependents].append(subject)
            instructions[subject].add(
                Instruction(
                    instruction_type=BETWEEN, dependents=(dependents[0], dependents[1])
                )
            )
            instructions[dependent2].add(
                Instruction(instruction_type=EXTENDS, dependents=(dependent1, subject))
            )
            instructions[dependent1].add(
                Instruction(instruction_type=EXTENDS, dependents=(dependent2, subject))
            )

    # Add equivalent instructions for equivalent between dependencies
    for _, subjects in between_instructions.items():
        for i, a in enumerate(subjects):
            for b in subjects[i + 1 :]:
                instructions[a].add(
                    Instruction(instruction_type=EQUIVALENT_TO, other=b)
                )
                instructions[b].add(
                    Instruction(instruction_type=EQUIVALENT_TO, other=a)
                )
    global debug

    xy = resolve_location("SHOVEL")
    assert xy is not None
    print(f"Part 1: {xy[0]},{xy[1]}")

    debug = do_part2
    if do_part2:
        debug = True
        xy = resolve_location("X")
        assert xy is not None
        print(f"Part 2: {xy[0]},{xy[1]}\n")


if __name__ == "__main__":
    solve(example_input, do_part2=False)
    solve(actual_input)
