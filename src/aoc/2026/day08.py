"""https://adventofcode.com/2026/day/8"""

from math import isqrt
from aoc_utils import get_input_data

actual_input = get_input_data(2026, 8)


example_input = """Seed: abcde
Password start: 60
Password length: 8"""


def min_n(x: int) -> int:
    if x <= 0:
        return 0
    n = (isqrt(8 * x + 1) - 1) // 2
    if n * (n + 1) // 2 < x:
        n += 1
    return n


def get_password_character_from_seed(seed: str, pos: int) -> str:
    if pos < len(seed):
        return seed[pos]
    n = min_n(pos - len(seed) + 1)
    length_password_after_prior_step = len(seed) + ((n - 1) * n // 2)
    pos_in_substring = pos - length_password_after_prior_step
    # But substring is reversed, so we need to find the correct index in the substring
    pos_in_substring = (n - 1) - pos_in_substring
    return get_password_character_from_seed(seed, n - 1 + pos_in_substring)


def get_password(seed: str, password_start: int, password_length: int) -> str:
    password = ""
    for i in range(password_length):
        # print(f"Getting character: {EXTENDED_PASSWORD[password_start - 1 + i]}")
        password += get_password_character_from_seed(seed, password_start - 1 + i)
    return password


def solve(inputs: str):
    lines = inputs.splitlines()
    seed = lines[0].split(": ")[1]
    password_start = int(lines[1].split(": ")[1])
    password_length = int(lines[2].split(": ")[1])

    print(f"Part 1: {get_password(seed, password_start, password_length)}")

    password_start += 100_000_000_000_000
    print(f"Part 2: {get_password(seed, password_start, password_length)}\n")


if __name__ == "__main__":
    solve(example_input)
    solve(actual_input)
    """
abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccd
abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccde
abcdeacbedccaedebcaecdebcaaccdebcdeaccdeb
"""
