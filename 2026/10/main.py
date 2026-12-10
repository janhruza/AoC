"""
Day 10: Icy Expanse

Find the minimum sequential moves (Part 1) and minimum broadcast instructions
(Part 2) required to guide all robots in each isolated labyrinth region into
distinct shelters using precomputed BFS distances and fast A* search.

"""

import heapq
import math
import sys
from collections import deque

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def parse_regions(data: list[str]) -> list[list[str]]:
    regions: list[list[str]] = []
    current: list[str] = []

    for line in data:
        if line.strip():
            current.append(line)
        elif current:
            regions.append(current)
            current = []

    if current:
        regions.append(current)

    return regions


def bfs_from(grid: list[str], start: tuple[int, int]) -> dict[tuple[int, int], int]:
    rows, cols = len(grid), len(grid[0])
    dist = {start: 0}
    queue = deque([start])

    while queue:
        r, c = queue.popleft()
        nd = dist[(r, c)] + 1
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                if (nr, nc) not in dist:
                    dist[(nr, nc)] = nd
                    queue.append((nr, nc))
    return dist


def hungarian_min_cost(cost_matrix: list[list[int]]) -> int:
    """Solve rectangular min-cost assignment (k rows <= m cols) in O(k^2 * m)."""
    k = len(cost_matrix)
    m = len(cost_matrix[0])
    u = [0] * (k + 1)
    v = [0] * (m + 1)
    p = [0] * (m + 1)
    way = [0] * (m + 1)

    for i in range(1, k + 1):
        p[0] = i
        j0 = 0
        minv = [10**9] * (m + 1)
        used = [False] * (m + 1)
        row = cost_matrix[i - 1]
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = 10**9
            j1 = 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = row[j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    return -v[0]


def can_execute_without_detours(
    grid: list[str],
    starts: list[tuple[int, int]],
    shelters: list[tuple[int, int]],
    shelter_dists: list[dict[tuple[int, int], int]],
    target_cost: int,
) -> bool:
    k = len(starts)
    m = len(shelters)
    cost_matrix = [
        [shelter_dists[s_idx].get(starts[r_idx], 10**8) for s_idx in range(m)]
        for r_idx in range(k)
    ]
    rows, cols = len(grid), len(grid[0])
    remaining_robots = set(range(k))
    remaining_shelters = set(range(m))
    current_pos = list(starts)

    def bfs_avoiding(src: tuple[int, int], dst: tuple[int, int], blocked: set[tuple[int, int]]) -> int:
        if src == dst:
            return 0
        q = deque([(src[0], src[1], 0)])
        seen = {src}
        while q:
            r, c, d = q.popleft()
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                nxt = (nr, nc)
                if nxt == dst:
                    return d + 1
                if (
                    0 <= nr < rows
                    and 0 <= nc < cols
                    and grid[nr][nc] != "#"
                    and nxt not in blocked
                    and nxt not in seen
                ):
                    seen.add(nxt)
                    q.append((nr, nc, d + 1))
        return 10**8

    def schedule(spent: int) -> bool:
        if not remaining_robots:
            return spent == target_cost

        blocked = {current_pos[idx] for idx in range(k)}
        for r_idx in list(remaining_robots):
            src = current_pos[r_idx]
            blocked.remove(src)
            for s_idx in list(remaining_shelters):
                ideal = cost_matrix[r_idx][s_idx]
                if spent + ideal > target_cost:
                    continue
                if bfs_avoiding(src, shelters[s_idx], blocked) == ideal:
                    remaining_robots.remove(r_idx)
                    remaining_shelters.remove(s_idx)
                    current_pos[r_idx] = shelters[s_idx]
                    if schedule(spent + ideal):
                        return True
                    current_pos[r_idx] = src
                    remaining_shelters.add(s_idx)
                    remaining_robots.add(r_idx)
            blocked.add(src)
        return False

    return schedule(0)


def solve_region_part1(grid: list[str]) -> int:
    rows, cols = len(grid), len(grid[0])
    starts: list[tuple[int, int]] = []
    shelters: list[tuple[int, int]] = []
    cell_id: dict[tuple[int, int], int] = {}
    id_to_coord: list[tuple[int, int]] = []

    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch != "#":
                cid = len(id_to_coord)
                cell_id[(r, c)] = cid
                id_to_coord.append((r, c))
                if ch == "@":
                    starts.append((r, c))
                elif ch == "S":
                    shelters.append((r, c))

    neighbors = [
        tuple(cell_id[(r + dr, c + dc)] for dr, dc in DIRS if (r + dr, c + dc) in cell_id)
        for r, c in id_to_coord
    ]

    shelter_dists = [bfs_from(grid, s) for s in shelters]
    k, m = len(starts), len(shelters)
    cost_matrix = [
        [shelter_dists[s_idx].get(starts[r_idx], 10**8) for s_idx in range(m)]
        for r_idx in range(k)
    ]
    lower_bound = hungarian_min_cost(cost_matrix)

    if can_execute_without_detours(grid, starts, shelters, shelter_dists, lower_bound):
        return lower_bound

    dist_table = [
        [shelter_dists[s_idx].get(coord, 10**8) for s_idx in range(m)]
        for coord in id_to_coord
    ]
    shelter_ids = frozenset(cell_id[s] for s in shelters)

    initial_state = tuple(sorted(cell_id[s] for s in starts))
    h0 = hungarian_min_cost([dist_table[cid] for cid in initial_state])
    pq: list[tuple[int, int, tuple[int, ...]]] = [(h0, 0, initial_state)]
    best_g: dict[tuple[int, ...], int] = {initial_state: 0}

    while pq:
        _, g, state = heapq.heappop(pq)
        if g > best_g.get(state, 10**9):
            continue
        if all(cid in shelter_ids for cid in state):
            return g

        ng = g + 1
        for i, cid in enumerate(state):
            for nxt in neighbors[cid]:
                if nxt not in state:
                    lst = list(state)
                    lst[i] = nxt
                    nxt_state = tuple(sorted(lst))
                    if ng < best_g.get(nxt_state, 10**9):
                        best_g[nxt_state] = ng
                        h = hungarian_min_cost([dist_table[x] for x in nxt_state])
                        heapq.heappush(pq, (ng + h, ng, nxt_state))

    raise ValueError("No valid shelter evacuation found for region.")


def solve_region_part2(grid: list[str]) -> int:
    """Minimum broadcast instructions so all robots simultaneously occupy distinct shelters."""
    rows, cols = len(grid), len(grid[0])
    starts: list[tuple[int, int]] = []
    shelters: list[tuple[int, int]] = []
    cell_id: dict[tuple[int, int], int] = {}
    id_to_coord: list[tuple[int, int]] = []

    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch != "#":
                cid = len(id_to_coord)
                cell_id[(r, c)] = cid
                id_to_coord.append((r, c))
                if ch == "@":
                    starts.append((r, c))
                elif ch == "S":
                    shelters.append((r, c))

    # Precompute next cell ID in each of the 4 directions (-1 if blocked by wall '#')
    dir_next: list[list[int]] = [[-1] * len(id_to_coord) for _ in range(4)]
    for cid, (r, c) in enumerate(id_to_coord):
        for d_idx, (dr, dc) in enumerate(DIRS):
            nxt_cid = cell_id.get((r + dr, c + dc), -1)
            dir_next[d_idx][cid] = nxt_cid

    # Precompute admissible lower-bound distance to nearest shelter for every walkable tile
    shelter_dists = [bfs_from(grid, s) for s in shelters]
    min_shelter_dist = [
        min((sd.get(coord, 10**8) for sd in shelter_dists), default=10**8)
        for coord in id_to_coord
    ]
    shelter_ids = frozenset(cell_id[s] for s in shelters)

    # Sort order per direction so front-most robots resolve their move before trailing robots
    # DIRS: 0=Up (-1,0), 1=Down (1,0), 2=Left (0,-1), 3=Right (0,1)
    sort_keys = [
        lambda cid: id_to_coord[cid][0],     # Up: smallest row first
        lambda cid: -id_to_coord[cid][0],    # Down: largest row first
        lambda cid: id_to_coord[cid][1],     # Left: smallest col first
        lambda cid: -id_to_coord[cid][1],    # Right: largest col first
    ]

    initial_state = tuple(sorted(cell_id[s] for s in starts))
    h0 = max((min_shelter_dist[cid] for cid in initial_state), default=0)
    pq: list[tuple[int, int, tuple[int, ...]]] = [(h0, 0, initial_state)]
    best_g: dict[tuple[int, ...], int] = {initial_state: 0}

    while pq:
        _, g, state = heapq.heappop(pq)
        if g > best_g.get(state, 10**9):
            continue

        if all(cid in shelter_ids for cid in state):
            return g

        ng = g + 1
        for d_idx in range(4):
            nxt_map = dir_next[d_idx]
            ordered = sorted(state, key=sort_keys[d_idx])
            occupied = set(ordered)
            moved_list: list[int] = []

            for cid in ordered:
                target = nxt_map[cid]
                if target != -1 and target not in occupied:
                    occupied.remove(cid)
                    occupied.add(target)
                    moved_list.append(target)
                else:
                    moved_list.append(cid)

            nxt_state = tuple(sorted(moved_list))
            if nxt_state != state and ng < best_g.get(nxt_state, 10**9):
                best_g[nxt_state] = ng
                h = max((min_shelter_dist[cid] for cid in nxt_state), default=0)
                heapq.heappush(pq, (ng + h, ng, nxt_state))

    raise ValueError("No valid broadcast evacuation found for region.")


def part1(data: list[str]) -> int:
    return math.prod(solve_region_part1(region) for region in parse_regions(data))


def part2(data: list[str]) -> int:
    return math.prod(solve_region_part2(region) for region in parse_regions(data))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("No argument passed.", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1], "r") as f:
        data = f.read().splitlines()

    print(f"part1: {part1(data)}")
    print(f"part2: {part2(data)}")