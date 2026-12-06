"""
Day 6: Obscured Airfield

Reconstruct a square grid of airfield lights from an undirected
adjacency list of wire connections and identify the center light.

"""

import sys
from collections import defaultdict


def parse_graph(data: list[str]) -> dict[str, set[str]]:
    graph = defaultdict(set)
    for line in data:
        if not line.strip():
            continue
        node, targets = line.split("-")
        for target in targets.split(","):
            graph[node].add(target)
            graph[target].add(node)
    return graph

def part1(data: list[str]) -> str:
    graph = parse_graph(data)

    # Peel outer layers (nodes with fewer than 4 neighbors) until only the center remains
    while len(graph) > 1:
        outer_nodes = {node for node, neighbors in graph.items() if len(neighbors) < 4}
        for node in outer_nodes:
            del graph[node]
        for neighbors in graph.values():
            neighbors -= outer_nodes

    return next(iter(graph))

def build_grid(graph: dict[str, set[str]]) -> dict[str, tuple[int, int]]:
    # 1. Start at any corner (a node with degree 2) at (0, 0)
    corner = next(node for node, nbrs in graph.items() if len(nbrs) == 2)
    pos = {corner: (0, 0)}
    placed = {corner}

    # 2. Walk along the top edge (r = 0) until we hit the next corner
    curr = corner
    col = 1
    while True:
        # Next top-edge neighbor is unplaced and lies on the boundary (degree < 4)
        nxt = next(
            nbr for nbr in graph[curr]
            if nbr not in placed and len(graph[nbr]) < 4
        )
        pos[nxt] = (0, col)
        placed.add(nxt)
        curr = nxt
        col += 1
        if len(graph[curr]) == 2:  # Reached the top-right corner
            break

    n = col  # Grid dimension (N x N)
    grid_nodes = {(0, c): node for node, (r, c) in pos.items()}

    # 3. Fill remaining rows top-to-bottom: each node has exactly one unplaced neighbor below it
    for r in range(1, n):
        for c in range(n):
            above = grid_nodes[(r - 1, c)]
            nxt = next(nbr for nbr in graph[above] if nbr not in placed)
            pos[nxt] = (r, c)
            grid_nodes[(r, c)] = nxt
            placed.add(nxt)

    return pos


def part2(data: list[str]) -> str:
    graph = parse_graph(data)
    pos = build_grid(graph)

    anchors = {
        "1": (47, 30),
        "2": (29, 59),
        "3": (56, 35),
    }

    transforms = [
        lambda r, c: (r, c),
        lambda r, c: (r, -c),
        lambda r, c: (-r, c),
        lambda r, c: (-r, -c),
        lambda r, c: (c, r),
        lambda r, c: (c, -r),
        lambda r, c: (-c, r),
        lambda r, c: (-c, -r),
    ]

    for tf in transforms:
        r1, c1 = pos["1"]
        dx1, dy1 = tf(r1, c1)
        tx1, ty1 = anchors["1"]
        off_x, off_y = tx1 - dx1, ty1 - dy1

        if all(
            (tf(*pos[node])[0] + off_x, tf(*pos[node])[1] + off_y) == target
            for node, target in anchors.items()
        ):
            r_target, c_target = pos["2026"]
            dx, dy = tf(r_target, c_target)
            return f"{dx + off_x},{dy + off_y}"

    raise ValueError("No valid orientation found")

if __name__ == "__main__":
    if len(sys.argv) <= 1:
        print("No arguments passed.", file = sys.stderr)
        sys.exit(1)

    data = []
    with open(sys.argv[1], "r") as file:
        data = file.read().splitlines()

    print(f"part1: {part1(data)}")
    print(f"part2: {part2(data)}")