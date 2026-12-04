"""https://adventofcode.com/2026/day/4"""

from itertools import product

from aoc_utils import get_input_data

actual_input = get_input_data(2026, 4)


example_input = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""

BARCODE_COLOURS = "roygbv"
ILLEGIBLE_COLOUR = "?"


def find_minimal_instruction(barcode: str) -> str:
    for n in range(1, len(barcode) + 1):
        instruction = barcode[:n]

        illegible_positions = [
            i for i, c in enumerate(instruction) if c == ILLEGIBLE_COLOUR
        ]

        instructions_to_test = []
        if len(illegible_positions) > 0:
            for replacements in product(
                BARCODE_COLOURS, repeat=len(illegible_positions)
            ):
                temp_instruction = list(instruction)
                for pos, char in zip(illegible_positions, replacements):
                    temp_instruction[pos] = char
                instructions_to_test.append("".join(temp_instruction))
        else:
            instructions_to_test.append(instruction)

        for instruction_to_test in instructions_to_test:
            barcode_to_test = (
                instruction_to_test * ((len(barcode) // len(instruction_to_test)) + 1)
            )[: len(barcode)]
            if all(
                c == ILLEGIBLE_COLOUR or c == barcode_to_test[i]
                for i, c in enumerate(barcode)
            ):
                return instruction_to_test
    raise ValueError(f"No valid instruction found for barcode: {barcode}")


def solve(inputs: str):
    barcodes = inputs.splitlines()

    instruction_tally = 0
    for barcode in barcodes:
        instruction_tally += len(find_minimal_instruction(barcode))
    print(f"Part 1: {instruction_tally}")

    # print(f"Part 2: {len(find_minimal_instruction("".join(barcodes)))}\n")


if __name__ == "__main__":
    solve(example_input)
    # solve(actual_input)
