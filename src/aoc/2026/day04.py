"""https://adventofcode.com/2026/day/4"""

from itertools import product

from aoc_utils import get_input_data

actual_input = get_input_data(2026, 4)


example_input = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r"""


ILLEGIBLE_COLOUR = "?"


def find_minimal_instruction_length(barcode: str) -> int:
    for instruction_length in range(1, len(barcode) + 1):
        good_instruction = True
        for i in range(0, instruction_length):
            colours_at_i = [
                barcode[j]
                for j in range(i, len(barcode), instruction_length)
                if barcode[j] != ILLEGIBLE_COLOUR
            ]
            if colours_at_i and len(set(colours_at_i)) > 1:
                good_instruction = False
                break
        if good_instruction:
            return instruction_length

    raise ValueError(f"No valid instruction found for barcode: {barcode}")


def solve(inputs: str):
    barcodes = inputs.splitlines()

    instruction_tally = 0
    for barcode in barcodes:
        instruction_tally += find_minimal_instruction_length(barcode)
    print(f"Part 1: {instruction_tally}")

    print(f"Part 2: {find_minimal_instruction_length("".join(barcodes))}\n")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
