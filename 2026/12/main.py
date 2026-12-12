"""
Day 12: Unfathomable Workshop

Compute the shortest path across an 8-level recursively expanded labyrinth
using bottom-up hierarchical graph contraction over each room's 4 boundary
doorways (N, S, E, W) and Dijkstra's algorithm. Part 2 concludes the story
upon delivering all collected supplies to Santa's receiving department.

"""

import heapq
import math
import sys
from collections import deque

# Cardinal directions, coordinate offsets, and opposite wall mapping for inter-room steps
DIRS = ("N", "S", "W", "E")
STEP_DELTA = {"N": (-1, 0), "S": (1, 0), "W": (0, -1), "E": (0, 1)}
OPPOSITE = {"N": "S", "S": "N", "W": "E", "E": "W"}


def parse_schematic(data: list[str]) -> dict[str, tuple[list[str], list[str]]]:
    """Parse Room "<char>": blocks into {name: (recursive_grid, mundane_grid)}."""
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    i = 0
    n = len(data)

    while i < n:
        line = data[i].strip()
        if not line:
            i += 1
            continue

        if line.startswith('Room "') and line.endswith('":'):
            name = line[6:-2]
            i += 1
            while i < n and not data[i].strip():
                i += 1

            # First block under room header: recursive expansion template
            rec_grid: list[str] = []
            while i < n and data[i].strip():
                rec_grid.append(data[i].strip())
                i += 1

            while i < n and not data[i].strip():
                i += 1

            # Second block under room header: base mundane wall/floor layout
            mun_grid: list[str] = []
            while i < n and data[i].strip():
                mun_grid.append(data[i].strip())
                i += 1

            rooms[name] = (rec_grid, mun_grid)
        else:
            i += 1

    return rooms


def compute_mundane_door_distances(grid: list[str]) -> dict[tuple[str, str], int]:
    """Find shortest internal step distances between the 4 single boundary openings."""
    size = len(grid)
    doors: dict[str, tuple[int, int]] = {}

    # Locate the unique opening '.' along each of the four outer walls
    for idx in range(size):
        if grid[0][idx] == ".":
            doors["N"] = (0, idx)
        if grid[size - 1][idx] == ".":
            doors["S"] = (size - 1, idx)
        if grid[idx][0] == ".":
            doors["W"] = (idx, 0)
        if grid[idx][size - 1] == ".":
            doors["E"] = (idx, size - 1)

    # Run BFS from each doorway to measure exact walking steps to the other doorways
    pair_dists: dict[tuple[str, str], int] = {}
    for start_dir, start_pos in doors.items():
        dist = {start_pos: 0}
        q = deque([start_pos])
        while q:
            r, c = q.popleft()
            nd = dist[(r, c)] + 1
            for dr, dc in STEP_DELTA.values():
                nr, nc = r + dr, c + dc
                if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == "." and (nr, nc) not in dist:
                    dist[(nr, nc)] = nd
                    q.append((nr, nc))

        for end_dir, end_pos in doors.items():
            if end_pos in dist:
                pair_dists[(start_dir, end_dir)] = dist[end_pos]

    return pair_dists


def build_level_graph(
    rec_grid: list[str],
    sub_dists: dict[str, dict[tuple[str, str], int]],
) -> tuple[
    dict[tuple[int, int, str], list[tuple[tuple[int, int, str], int]]],
    dict[str, list[tuple[int, int, str]]],
]:
    """Build contracted doorway graph for a recursive template grid.

    Each sub-room at (r, c) is represented by 4 portal nodes: (r, c, 'N'/'S'/'W'/'E').
    """
    size = len(rec_grid)
    adj: dict[tuple[int, int, str], list[tuple[tuple[int, int, str], int]]] = {}

    for r in range(size):
        for c in range(size):
            room_name = rec_grid[r][c]
            inner = sub_dists[room_name]

            # 1. Internal edges: crossing through sub-room (r, c) from doorway d1 to d2
            for d1 in DIRS:
                u = (r, c, d1)
                adj.setdefault(u, [])
                for d2 in DIRS:
                    if d1 != d2 and (d1, d2) in inner:
                        adj[u].append(((r, c, d2), inner[(d1, d2)]))

            # 2. External edges: stepping 1 tile across a shared wall into an adjacent sub-room
            for d, (dr, dc) in STEP_DELTA.items():
                nr, nc = r + dr, c + dc
                if 0 <= nr < size and 0 <= nc < size:
                    adj[(r, c, d)].append(((nr, nc, OPPOSITE[d]), 1))

    # Collect outer-edge portals of the entire template grid for each cardinal side
    boundary_ports = {
        "N": [(0, c, "N") for c in range(size)],
        "S": [(size - 1, c, "S") for c in range(size)],
        "W": [(r, 0, "W") for r in range(size)],
        "E": [(r, size - 1, "E") for r in range(size)],
    }
    return adj, boundary_ports


def dijkstra_multi_source(
    adj: dict[tuple[int, int, str], list[tuple[tuple[int, int, str], int]]],
    sources: list[tuple[int, int, str]],
) -> dict[tuple[int, int, str], int]:
    """Shortest path distances from any node in `sources` to all reachable portals."""
    dist = {src: 0 for src in sources}
    pq = [(0, src) for src in sources]
    heapq.heapify(pq)

    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, math.inf):
            continue
        for v, w in adj.get(u, ()):
            nd = d + w
            if nd < dist.get(v, math.inf):
                dist[v] = nd
                heapq.heappush(pq, (nd, v))

    return dist


def contract_room_level(
    rec_grid: list[str],
    sub_dists: dict[str, dict[tuple[str, str], int]],
) -> dict[tuple[str, str], int]:
    """Collapse a recursive room into a 4x4 doorway distance table for the next level."""
    adj, boundary_ports = build_level_graph(rec_grid, sub_dists)
    pair_dists: dict[tuple[str, str], int] = {}

    for d_start in DIRS:
        dist = dijkstra_multi_source(adj, boundary_ports[d_start])
        for d_end in DIRS:
            best = min((dist.get(node, math.inf) for node in boundary_ports[d_end]), default=math.inf)
            if best < math.inf:
                pair_dists[(d_start, d_end)] = int(best)

    return pair_dists


def solve_workshop(data: list[str], expansions: int) -> int:
    rooms = parse_schematic(data)

    # Level 0: base distances between doorways of mundane-mode rooms
    current_dists: dict[str, dict[tuple[str, str], int]] = {
        name: compute_mundane_door_distances(mun_grid)
        for name, (_, mun_grid) in rooms.items()
    }

    # Levels 1..expansions: iteratively contract each room's recursive grid into 4 boundary doors
    for _ in range(expansions):
        current_dists = {
            name: contract_room_level(rec_grid, current_dists)
            for name, (rec_grid, _) in rooms.items()
        }

    # Final traversal across top-level room "T": any leftmost ('W') tile to any rightmost ('E') tile
    adj, boundary_ports = build_level_graph(rooms["T"][0], current_dists)
    dist = dijkstra_multi_source(adj, boundary_ports["W"])
    best = min((dist.get(node, math.inf) for node in boundary_ports["E"]), default=math.inf)

    if best == math.inf:
        raise ValueError("No valid path from leftmost to rightmost column.")
    return int(best)


def part1(data: list[str]) -> int:
    return solve_workshop(data, expansions=8)


def part2(data: list[str]) -> str:
    return "Merry Christmas! All 24 stars collected!"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("No argument passed.", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1], "r") as f:
        data = f.read().splitlines()

    print(f"part1: {part1(data)}")
    print(f"part2: {part2(data)}")