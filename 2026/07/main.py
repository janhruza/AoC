"""
Day 7: Lava Flows

Resolve 2D coordinate definitions from absolute positions, relative offsets,
and midpoints to locate the backup SHOVEL and the buried barrel marked X.
"""

import sys
from fractions import Fraction

def parse_coords(pair: str) -> tuple[int, int]:
    x, y = pair.split(",")
    return int(x), int(y)


def parse_rules(data: list[str]) -> list[tuple]:
    rules = []
    for line in data:
        parts = line.split()
        if not parts:
            continue

        name = parts[0]
        if parts[2] == "at":
            x, y = parse_coords(parts[3])
            rules.append(("at", name, x, y))
        elif parts[2] == "between":
            rules.append(("between", name, parts[3], parts[5]))
        else:  # "... is +17,-161 from A"
            dx, dy = parse_coords(parts[2])
            rules.append(("offset", name, dx, dy, parts[4]))

    return rules


def solve_coordinate(rules: list[tuple], target: str, axis: int) -> int:
    # Each rule becomes a linear equation: coeffs[var] * var + ... = rhs
    equations: list[tuple[dict[str, Fraction], Fraction]] = []

    for rule in rules:
        if rule[0] == "at":
            _, name, x, y = rule
            val = x if axis == 0 else y
            equations.append(({name: Fraction(1)}, Fraction(val)))
        elif rule[0] == "offset":
            _, y_name, dx, dy, x_name = rule
            delta = dx if axis == 0 else dy
            equations.append(({y_name: Fraction(1), x_name: Fraction(-1)}, Fraction(delta)))
        elif rule[0] == "between":
            _, z_name, a_name, b_name = rule
            equations.append((
                {z_name: Fraction(2), a_name: Fraction(-1), b_name: Fraction(-1)},
                Fraction(0),
            ))

    # Eliminate variables one by one (except target) using Gaussian elimination
    all_vars = {var for coeffs, _ in equations for var in coeffs}
    for var in all_vars:
        if var == target:
            continue

        pivot_idx = next((i for i, (coeffs, _) in enumerate(equations) if coeffs.get(var, 0) != 0), None)
        if pivot_idx is None:
            continue

        pivot_coeffs, pivot_rhs = equations.pop(pivot_idx)
        pivot_val = pivot_coeffs[var]

        for i, (coeffs, rhs) in enumerate(equations):
            factor = coeffs.get(var, Fraction(0))
            if factor == 0:
                continue
            scale = factor / pivot_val
            for k, v in pivot_coeffs.items():
                new_v = coeffs.get(k, Fraction(0)) - scale * v
                if new_v == 0:
                    coeffs.pop(k, None)
                else:
                    coeffs[k] = new_v
            equations[i] = (coeffs, rhs - scale * pivot_rhs)

    for coeffs, rhs in equations:
        if list(coeffs.keys()) == [target]:
            return int(rhs / coeffs[target])

    raise ValueError(f"Target '{target}' could not be resolved.")


def find_target(data: list[str], target: str) -> str:
    rules = parse_rules(data)
    x = solve_coordinate(rules, target, axis=0)
    y = solve_coordinate(rules, target, axis=1)
    return f"{x},{y}"


def part1(data: list[str]) -> str:
    return find_target(data, "SHOVEL")


def part2(data: list[str]) -> str:
    return find_target(data, "X")


if __name__ == "__main__":
    if len(sys.argv) <= 1:
        print("No arguments passed.", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1], "r") as file:
        data = file.readlines()

    print(f"part1: {part1(data)}")
    print(f"part2: {part2(data)}")