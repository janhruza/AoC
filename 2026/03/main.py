"""
Day 3: Foggy Forest

Count all grid-aligned and arbitrarily rotated squares formed by
four trees (#) at their corners on a 2D forest map.

"""

import sys

def part1(data:list[str]) -> int:
    """
    Calculate the number of squares.
    """

    # map size
    height = len(data)
    width = len(data[0])
    count = 0

    # go through every cell to find the top-left corner of a square
    for r in range(height):
        for c in range(width):
            if data[r][c] != "#":
                # this cell is not a tree
                continue

            # check all possible squares from this top-left corner
            for d in range(1, min(height - 1 - r, width - 1 - c) + 1):
                # check the other three corners of this possible square
                if data[r][c+d] == "#" and data[r+d][c] == "#" and data[r+d][c+d] == "#":
                    count += 1

    return count

def part2(data: list[str]) -> int:
    """
    Calculate the number of squares at any rotation with trees ('#') at all four corners.
    """
    height = len(data)
    width = len(data[0])

    # Collect coordinates of all trees for O(1) lookup and automatic bounds checking
    trees = {
        (r, c)
        for r in range(height)
        for c in range(width)
        if data[r][c] == "#"
    }

    count = 0

    for r, c in trees:
        # Try all side vectors (dr, dc) pointing down-right (dr >= 0, dc >= 1)
        # so each square is uniquely counted from its topmost/leftmost corner
        for dr in range(height - r):
            for dc in range(1, width - c):
                # Check the other three corners rotated by 90 degrees
                if ((r + dr, c + dc) in trees
                    and (r + dc, c - dr) in trees
                    and (r + dr + dc, c + dc - dr) in trees):
                    count += 1

    return count

# main code
if __name__ == "__main__":

    # arguments check
    if len(sys.argv) <= 1:
        print("Missing input file.", file=sys.stderr)
        sys.exit(1)

    # read the input data
    data = []
    with open(sys.argv[1], "r") as file:
        data = file.read().splitlines()

    # final output
    print(f"part1: {part1(data)}")
    print(f"part2: {part2(data)}")