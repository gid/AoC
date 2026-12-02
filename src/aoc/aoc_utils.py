"""Shared Advent of Code helpers for all seasons.

Day scripts import this as `from aoc_utils import ...`; `src/aoc` must be on the import path
(see README – Setup).
"""

import datetime
import functools
import os
import sys
import time
from pathlib import Path

import requests

ROOT_DIRECTORY = Path(__file__).resolve().parent

STUB_TEMPLATE = '''"""https://adventofcode.com/{year}/day/{day}"""

from aoc_utils import get_input_data

actual_input = get_input_data({year}, {day})


example_input = """xxx"""


def solve(inputs: str):
    values = tuple(map(int, inputs.splitlines()))

    print(f"Part 1: {{False}}")
    print(f"Part 2: {{False}}\\n")


if __name__ == "__main__":
    solve(example_input)
    # solve(actual_input)
'''


def days_in_year(year: int) -> int:
    """AoC ran 25 days up to 2024 and 12 days from 2025."""
    return 25 if year <= 2024 else 12


def download_input_data(year: int, day: int) -> str:
    session_cookie = os.environ.get("AOC_SESSION_COOKIE")
    if not session_cookie:
        raise ValueError("AOC_SESSION_COOKIE environment variable not set")
    url = f"https://adventofcode.com/{year}/day/{day}/input"
    response = requests.get(url, cookies={"session": session_cookie})
    response.raise_for_status()
    return response.text.strip("\n")


def get_input_data(year: int, day: int) -> str:
    """Get input data for the specified year/day (saving locally if not yet downloaded)"""
    inputs_directory = ROOT_DIRECTORY / str(year) / "inputs"
    filename = inputs_directory / f"day{day:02d}_input.txt"
    try:
        return filename.read_text()
    except FileNotFoundError:
        inputs_directory.mkdir(parents=True, exist_ok=True)
        input_data = download_input_data(year, day)
        filename.write_text(input_data)
        return input_data


def download_archive_inputs(start_year: int = 2015, end_year: int | None = None):
    """Download input data for the specified years (inclusive) into each year's inputs folder"""
    end_year = end_year or datetime.date.today().year
    for year in range(start_year, end_year + 1):
        for day in range(1, days_in_year(year) + 1):
            get_input_data(year, day)


def generate_stub_files(year: int):
    """Generate stub files for the specified year, leaving any existing day files untouched"""
    year_directory = ROOT_DIRECTORY / str(year)
    year_directory.mkdir(parents=True, exist_ok=True)
    (year_directory / "__init__.py").touch(exist_ok=True)
    for day in range(1, days_in_year(year) + 1):
        stub = year_directory / f"day{day:02d}.py"
        if not stub.exists():
            stub.write_text(STUB_TEMPLATE.format(year=year, day=day))


def print_time_taken(func):
    @functools.wraps(func)
    def _wrapped_func(*args, **kwargs):
        start_time = time.perf_counter()
        retval = func(*args, **kwargs)
        time_taken = time.perf_counter() - start_time
        if time_taken > 1.0:
            time_str = f"{time_taken:.2f}s"
        elif time_taken > 0.001:
            time_str = f"{time_taken * 1_000:.2f}ms"
        elif time_taken > 0.000_001:
            time_str = f"{time_taken * 1_000_000:.2f}µs"
        else:
            time_str = f"{time_taken * 1_000_000_000:.2f}ns"
        print(f"Time taken: {time_str}\n")
        return retval

    return _wrapped_func


if __name__ == "__main__":
    # Usage: python src/aoc/aoc_utils.py [year]  (defaults to the current year)
    generate_stub_files(
        int(sys.argv[1]) if len(sys.argv) > 1 else datetime.date.today().year
    )
