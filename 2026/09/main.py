"""
Day 9: Peaceful Parlor

Iteratively deduce damaged PCB traces on an arbitrary-sized grid using local
degree-2 connectivity constraints and complete the single closed Hamiltonian
circuit via sparse, non-recursive broken-profile dynamic programming.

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

# direction -> (row_delta, col_delta, opposite_direction)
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
    if not grid:
        return grid
    rows, cols = len(grid), len(grid[0])
    changed = True
    while changed:
        changed = False
        for r, c in product(range(rows), range(cols)):
            if grid[r][c] == "." and len(cands := get_candidates(grid, r, c)) == 1:
                grid[r][c] = cands[0]
                changed = True
    return grid


def canonicalize_sparse(
    v_items: list[tuple[int, int]], left_id: int
) -> tuple[tuple[tuple[int, int], ...], int]:
    """Relabel component IDs in order of appearance across sorted active columns + left edge."""
    mapping: dict[int, int] = {}
    next_id = 1
    out_v: list[tuple[int, int]] = []

    for col, cid in v_items:
        mapped = mapping.get(cid)
        if mapped is None:
            mapped = mapping[cid] = next_id
            next_id += 1
        out_v.append((col, mapped))

    out_left = 0
    if left_id:
        out_left = mapping.get(left_id, next_id)

    return tuple(out_v), out_left


def solve_sparse_dp(grid: list[list[str]]) -> int:
    """Non-recursive broken-profile DP storing only active (non-zero) frontier edges."""
    if not grid or not grid[0]:
        return 0

    rows, cols = len(grid), len(grid[0])
    last_trace = None
    for r in range(rows - 1, -1, -1):
        for c in range(cols - 1, -1, -1):
            if grid[r][c] != "#":
                last_trace = (r, c)
                break
        if last_trace is not None:
            break

    if last_trace is None:
        return 0

    # State: (tuple of sorted (col, comp_id) for vertical cut edges, left_edge comp_id)
    dp: dict[tuple[tuple[tuple[int, int], ...], int], int] = {((), 0): 0}

    for r in range(rows):
        for c in range(cols):
            cell = grid[r][c]
            allowed_pipes = (
                (cell,) if cell in PIPES else (() if cell == "#" else tuple(get_candidates(grid, r, c)))
            )
            pos_factor = 1 + r + 1000 * c
            is_last = (r, c) == last_trace
            next_dp: dict[tuple[tuple[tuple[int, int], ...], int], int] = {}

            for (v_edges, left_id), cost in dp.items():
                # Find if column `c` has an incoming vertical wire from above
                up_id = 0
                idx = -1
                for i, (col, cid) in enumerate(v_edges):
                    if col == c:
                        up_id = cid
                        idx = i
                        break
                    if col > c:
                        idx = i
                        break
                else:
                    idx = len(v_edges)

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
                    if c == cols - 1 and "E" in dirs:
                        continue

                    new_cost = cost + PRINT_TIME[pipe] * pos_factor

                    if up_id > 0 and left_id > 0:
                        # "J": connects top and left
                        if up_id == left_id:
                            if not is_last:
                                continue
                            new_v = list(v_edges[:idx]) + list(v_edges[idx + 1 :])
                            state = canonicalize_sparse(new_v, 0)
                        else:
                            keep, replace = (up_id, left_id) if up_id < left_id else (left_id, up_id)
                            raw_v = [
                                (col, keep if cid == replace else cid)
                                for i, (col, cid) in enumerate(v_edges)
                                if i != idx
                            ]
                            state = canonicalize_sparse(raw_v, 0)

                    elif up_id > 0 or left_id > 0:
                        # "|", "-", "7", "L": extends an existing component without changing ID order
                        comp_id = up_id or left_id
                        new_left = comp_id if "E" in dirs else 0

                        if up_id > 0 and "S" in dirs:
                            # "|" keeps same (c, comp_id) at `idx`
                            state = (v_edges, 0)
                        elif up_id > 0:
                            # "L" removes (c, comp_id) from v_edges and sets left_id
                            new_v = v_edges[:idx] + v_edges[idx + 1 :]
                            state = (new_v, new_left)
                        elif "S" in dirs:
                            # "7" inserts (c, comp_id) at `idx` and clears left_id
                            new_v = v_edges[:idx] + ((c, comp_id),) + v_edges[idx:]
                            state = (new_v, 0)
                        else:
                            # "-" keeps v_edges untouched and passes left_id along
                            state = (v_edges, new_left)

                    else:
                        # "F": spawns a brand new component with two ends (south and east)
                        new_id = max((cid for _, cid in v_edges), default=0) + 1
                        raw_v = list(v_edges[:idx]) + [(c, new_id)] + list(v_edges[idx:])
                        state = canonicalize_sparse(raw_v, new_id)

                    if new_cost > next_dp.get(state, -1):
                        next_dp[state] = new_cost

            dp = next_dp

    return dp[((), 0)]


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
    return solve_sparse_dp(grid)


if __name__ == "__main__":
    if len(sys.argv) <= 1:
        print("No args passed.", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1], "r") as file:
        data = file.read().splitlines()

    print(f"part1: {part1(data)}")
    print(f"part2: {part2(data)}")