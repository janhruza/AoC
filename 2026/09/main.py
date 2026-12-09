"""
Day 9: Peaceful Parlor

Iteratively deduce damaged PCB traces on a grid using local degree-2
connectivity constraints and solve the single closed Hamiltonian circuit
via broken-profile dynamic programming to compute the total print time.
"""

import sys
from itertools import product

PIPES = {
    "|": {"N", "S"},
    "-": {"E", "W"},
    "F": {"S", "E"},
    "7": {"S", "W"},
    "L": {"N", "E"},
    "J": {"N", "W"},
}

PRINT_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

DIRS = {
    "N": (-1, 0, "S"),
    "S": (1, 0, "N"),
    "W": (0, -1, "E"),
    "E": (0, 1, "W"),
}


def parse_grid(data: list[str]) -> list[list[str]]:
    return [list(line) for line in data if line]


def get_candidates(grid: list[list[str]], r: int, c: int) -> list[str]:
    rows, cols = len(grid), len(grid[0])
    must, cant = set(), set()

    for direction, (dr, dc, opp) in DIRS.items():
        nr, nc = r + dr, c + dc
        if not (0 <= nr < rows and 0 <= nc < cols) or grid[nr][nc] == "#":
            cant.add(direction)
        elif (neighbor := grid[nr][nc]) in PIPES:
            (must if opp in PIPES[neighbor] else cant).add(direction)

    return [p for p, dirs in PIPES.items() if must <= dirs and dirs.isdisjoint(cant)]


def repair_grid(grid: list[list[str]]) -> list[list[str]]:
    rows, cols = len(grid), len(grid[0])
    changed = True
    while changed:
        changed = False
        for r, c in product(range(rows), range(cols)):
            if grid[r][c] == "." and len(cands := get_candidates(grid, r, c)) == 1:
                grid[r][c] = cands[0]
                changed = True
    return grid


def canonicalize(profile: list[int]) -> tuple[int, ...]:
    mapping: dict[int, int] = {0: 0}
    next_id = 1
    out = []
    for val in profile:
        if val not in mapping:
            mapping[val] = next_id
            next_id += 1
        out.append(mapping[val])
    return tuple(out)


def solve_broken_profile(grid: list[list[str]]) -> int:
    rows, cols = len(grid), len(grid[0])
    last_trace = max(
        (r, c) for r, c in product(range(rows), range(cols)) if grid[r][c] != "#"
    )

    # State: (tuple of `cols` vertical edge component IDs, horizontal edge ID from left)
    dp: dict[tuple[tuple[int, ...], int], int] = {((0,) * cols, 0): 0}

    for r in range(rows):
        for c in range(cols):
            cell = grid[r][c]
            allowed_pipes = [cell] if cell in PIPES else (
                [] if cell == "#" else get_candidates(grid, r, c)
            )
            pos_factor = 1 + r + 1000 * c
            is_last = (r, c) == last_trace
            next_dp: dict[tuple[tuple[int, ...], int], int] = {}

            for (v_edges, h_edge), cost in dp.items():
                up_id = v_edges[c]
                left_id = h_edge

                if cell == "#":
                    if up_id == 0 and left_id == 0:
                        state = (v_edges, 0)
                        if cost > next_dp.get(state, -1):
                            next_dp[state] = cost
                    continue

                for pipe in allowed_pipes:
                    dirs = PIPES[pipe]
                    if ("N" in dirs) != (up_id > 0) or ("W" in dirs) != (left_id > 0):
                        continue
                    if "S" in dirs and (r + 1 >= rows or grid[r + 1][c] == "#"):
                        continue
                    if "E" in dirs and (c + 1 >= cols or grid[r][c + 1] == "#"):
                        continue

                    new_v = list(v_edges)
                    new_h = 0
                    new_cost = cost + PRINT_TIME[pipe] * pos_factor

                    if up_id > 0 and left_id > 0:
                        if up_id == left_id:
                            # Closes a loop: valid ONLY on the very last trace cell
                            if not is_last:
                                continue
                            new_v[c] = 0
                        else:
                            # Merge two distinct path components
                            keep, replace = min(up_id, left_id), max(up_id, left_id)
                            new_v = [keep if x == replace else x for x in new_v]
                            new_v[c] = 0
                    elif up_id > 0 or left_id > 0:
                        comp_id = up_id or left_id
                        new_v[c] = comp_id if "S" in dirs else 0
                        new_h = comp_id if "E" in dirs else 0
                    else:
                        # Brand new path corner ("F")
                        new_id = max(max(v_edges), left_id) + 1
                        new_v[c] = new_id
                        new_h = new_id

                    if c == cols - 1 and new_h != 0:
                        continue

                    # Canonicalize component IDs to merge equivalent frontier states
                    combined = canonicalize(new_v + [new_h])
                    state = (combined[:-1], combined[-1])
                    if new_cost > next_dp.get(state, -1):
                        next_dp[state] = new_cost

            dp = next_dp

    return dp[((0,) * cols, 0)]


def calculate_print_time(grid: list[list[str]]) -> int:
    return sum(
        PRINT_TIME[cell] * (1 + r + 1000 * c)
        for r, row in enumerate(grid)
        for c, cell in enumerate(row)
        if cell in PRINT_TIME
    )


def part1(data: list[str]) -> int:
    return calculate_print_time(repair_grid(parse_grid(data)))


def part2(data: list[str]) -> int:
    grid = repair_grid(parse_grid(data))
    return solve_broken_profile(grid)


if __name__ == "__main__":
    if len(sys.argv) <= 1:
        print("No args passed.", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1], "r") as file:
        data = file.read().splitlines()

    print(f"part1: {part1(data)}")
    print(f"part2: {part2(data)}")