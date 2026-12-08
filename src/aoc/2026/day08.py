"""https://adventofcode.com/2026/day/8"""

from aoc_utils import get_input_data

actual_input = get_input_data(2026, 8)


example_input = """Seed: abcde
Password start: 60
Password length: 8"""


def solve(inputs: str):
    lines = inputs.splitlines()
    seed = lines[0].split(": ")[1]
    password_start = int(lines[1].split(": ")[1])
    password_length = int(lines[2].split(": ")[1])

    password = seed
    n = 1

    while len(password) < password_start + password_length:
        sub_string = password[n - 1 : 2 * n - 1]
        password += sub_string[::-1]
        print(f"n={n}\npassword={password}\n\n")
        n += 1

    print(f"Part 1: {password[password_start-1:password_start+password_length-1]}")

    password_start += 100_000_000_000_000
    print(f"Part 2: {False}\n")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
