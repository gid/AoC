"""https://adventofcode.com/2026/day/7"""

from collections.abc import Callable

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

Coefficients = dict[str, float]
Equation = tuple[Coefficients, complex]


# Equation helpers ----------------------------------------------------------------------------------------
def between_equation(lhs: str, a: str, b: str) -> Equation:
    """'LHS is between A and B' becomes the constraint constraint  2*lhs - a - b = 0."""
    return ({lhs: 2, a: -1, b: -1}, 0j)


def offset_equation(lhs: str, a: str, k: complex) -> Equation:
    """'LHS is k from A' becomes the constraint  a  - lhs = k"""
    return ({a: 1, lhs: -1}, -complex(k))


# Solver --------------------------------------------------------------------------------------------------
def _reduce_with_known(
    equations: list[Equation],
    known_values: dict[str, complex],
    tol: float,
) -> list[Equation]:
    """Fold known values into the right-hand sides, leaving equations over the unknowns only."""
    rows: list[Equation] = []
    for coefficients, rhs in equations:
        unknown_coefficients: Coefficients = {}
        residual = complex(rhs)
        for name, coeff in coefficients.items():
            if name in known_values:
                residual -= coeff * known_values[name]
            else:
                unknown_coefficients[name] = unknown_coefficients.get(name, 0.0) + coeff
        unknown_coefficients = {
            n: c for n, c in unknown_coefficients.items() if abs(c) > tol
        }
        if unknown_coefficients:
            rows.append((unknown_coefficients, residual))
        elif abs(residual) > tol:  # abs() = distance of the 2D residual from origin
            raise ValueError(
                "Inconsistent equations: a known-only equation does not hold."
            )
    return rows


def _eliminate(
    coefficients: Coefficients,
    rhs: complex,
    pivots: dict[str, tuple[Coefficients, complex]],
    rank_of: Callable[[str], int],
    tol: float,
) -> tuple[str, Coefficients, complex] | None:
    """Reduce one row against the current pivots. Returns a new pivot (variable, normalised coefficients, normalised rhs)
    or None if the row collapses. Raises if the collapsed row demands 0 == nonzero."""
    while coefficients:
        column = min(coefficients, key=rank_of)
        if column in pivots:
            pivot_coefficients, pivot_rhs = pivots[column]
            factor = coefficients[column]  # real
            for name, pivot_coeff in pivot_coefficients.items():
                updated = coefficients.get(name, 0.0) - factor * pivot_coeff
                if abs(updated) <= tol:
                    coefficients.pop(name, None)
                else:
                    coefficients[name] = updated
            rhs -= factor * pivot_rhs  # complex -= real * complex
        else:
            lead = coefficients[column]  # real
            return column, {n: c / lead for n, c in coefficients.items()}, rhs / lead
    if abs(rhs) > tol:
        raise ValueError("Inconsistent equations.")
    return None


def solve_all(
    equations: list[Equation],
    known_values: dict[str, complex],
    tol: float = 1e-9,
) -> dict[str, complex]:
    """One elimination pass plus back-substitution. Returns {variable: value} for every variable the system determines
    (knowns included). Any variable absent from the result is not uniquely determined.
    """
    rows = _reduce_with_known(equations, known_values, tol)

    names = sorted({name for coefficients, _ in rows for name in coefficients})
    rank = {name: i for i, name in enumerate(names)}

    pivots: dict[str, tuple[Coefficients, complex]] = {}
    for coefficients, rhs in rows:
        new_pivot = _eliminate(coefficients, rhs, pivots, lambda v: rank[v], tol)
        if new_pivot is not None:
            variable, pivot_coefficients, pivot_rhs = new_pivot
            pivots[variable] = (pivot_coefficients, pivot_rhs)

    determined: dict[str, complex] = dict(known_values)
    for variable in sorted(pivots, key=lambda v: rank[v], reverse=True):
        coefficients, rhs = pivots[variable]
        value = rhs
        resolved = True
        for name, coeff in coefficients.items():
            if name == variable:
                continue
            if name in determined:  # higher-ranked, already back-substituted
                value -= coeff * determined[name]
            else:  # a free variable remains -> not determined
                resolved = False
                break
        if resolved:
            determined[variable] = value
    return determined


def solve_for_variable(
    target: str,
    equations: list[Equation],
    known_values: dict[str, complex],
    tol: float = 1e-9,
) -> complex:
    determined = solve_all(equations, known_values, tol)
    if target not in determined:
        raise ValueError(
            f"{target!r} is not uniquely determined by the given equations."
        )
    return determined[target]


# ---------------------------------------------------------------------------------------------------------


def solve(inputs: str, do_part2=True):

    known_values: dict[str, complex] = dict()
    equations: list[Equation] = []

    for line in inputs.splitlines():
        tokens = line.split()
        lhs = tokens[0]
        if " is at " in line:
            xy = tokens[-1].split(",")
            known_values[lhs] = complex(float(xy[0]), float(xy[1]))
        elif " from " in line:
            a = tokens[-1]
            xy = tokens[2].split(",")
            k = complex(float(xy[0]), float(xy[1]))
            equations.append(offset_equation(lhs, a, k))
        elif " between " in line:
            a, b = tokens[3], tokens[5]
            equations.append(between_equation(lhs, a, b))

    xy = solve_for_variable("SHOVEL", equations, known_values)
    print(f"Part 1: {int(xy.real)},{int(xy.imag)}")

    if do_part2:
        xy = solve_for_variable("X", equations, known_values)
        print(f"Part 2: {int(xy.real)},{int(xy.imag)}\n")
    else:
        print()


if __name__ == "__main__":
    solve(example_input, do_part2=False)
    solve(actual_input)
