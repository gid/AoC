"""https://adventofcode.com/2026/day/7"""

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


class Instruction:
    def __init__(self, line: str):
        tokens = line.split()
        self.subject = tokens[0]
        self.dependents = []
        self.location = None
        self.offset = (0, 0)
        self.type = None
        if " is at " in line:
            self.type = "at"
            self.location = tuple(map(int, tokens[-1].split(",")))
        elif " from " in line:
            self.type = "offset"
            self.offset = tuple(map(int, tokens[2].split(",")))
            self.dependents.append(tokens[-1])
        elif " between " in line:

            self.type = "between"
            self.dependents.append(tokens[3])
            self.dependents.append(tokens[5])

    def resolve_location(self, instructions):
        print(f"Getting location for {self.subject:8}", end="")
        if self.type == "at":
            print(f" -> Found it at {self.location}")
            return self.location
        elif self.type == "offset":
            print(f" -> Using offset instruction ({self.dependents[0]})")
            dependent_location = instructions[self.dependents[0]].resolve_location(
                instructions
            )
            return (
                dependent_location[0] + self.offset[0],
                dependent_location[1] + self.offset[1],
            )
        elif self.type == "between":
            print(f" -> Using between instruction ({self.dependents})")
            loc1 = instructions[self.dependents[0]].resolve_location(instructions)
            loc2 = instructions[self.dependents[1]].resolve_location(instructions)
            return ((loc1[0] + loc2[0]) // 2, (loc1[1] + loc2[1]) // 2)


def solve(inputs: str, do_part2=True):

    instructions = dict()

    shovel_instruction = None
    x_instruction = None
    for line in inputs.splitlines():
        instruction = Instruction(line)
        instructions[instruction.subject] = instruction
        if instruction.subject == "SHOVEL":
            shovel_instruction = instruction
        if instruction.subject == "X":
            x_instruction = instruction

    assert shovel_instruction is not None
    xy = shovel_instruction.resolve_location(instructions)
    print(f"Part 1: {xy[0]},{xy[1]}")

    # if do_part2:
    #     assert x_instruction is not None
    #     xy = x_instruction.resolve_location(instructions)
    #     print(f"Part 2: {xy[0]},{xy[1]}\n")


if __name__ == "__main__":
    solve(example_input, do_part2=False)
    solve(actual_input)
