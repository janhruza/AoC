"""
Day 2: Fulminating Farmland

Simulate a robot moving forward along a 6-color cycle to calculate total
travel distance (and maximize it by greedily reordering instructions).

"""

import sys
from collections import Counter

colors: dict[str, int] = {
    "r": 1,    # red
    "o": 2,    # orange
    "y": 3,    # yellow
    "g": 4,    # green
    "b": 5,    # blue
    "v": 6     # violet
}


def read_file(filename: str) -> str:
    with open(filename, "r") as file:
        return file.read().strip()


def part1(data: str) -> int:
    """
    Calculate the robot distance.
    """
    dist = 0
    current_pos = 1

    for c in data:
        target = colors[c]
        step = target - current_pos

        # robot only moves forward; wrap around the 6-color cycle if behind or on the same color
        if step <= 0:
            step += 6

        dist += step
        current_pos = target

    return dist


def part2(data: str) -> int:
    """
    Improvement for the longest steps (and distance).
    """
    counts = Counter(data)  # frequency map of remaining instructions
    dist = 0
    current_pos = 1

    for _ in data:
        best_step = 0
        best_color = ""

        # greedily pick the available color that maximizes the forward step (1..6)
        for color, count in counts.items():
            if count == 0:
                continue

            target = colors[color]
            step = target - current_pos

            # Wrap around the 6-color cycle
            if step <= 0:
                step += 6

            if step > best_step:
                best_step = step
                best_color = color

        counts[best_color] -= 1
        dist += best_step
        current_pos = colors[best_color]

    return dist


if __name__ == "__main__":
    if len(sys.argv) <= 1:
        sys.exit(1)

    data = read_file(sys.argv[1])

    # part 1
    print(f"part1: {part1(data)}")

    # part 2
    print(f"part2: {part2(data)}")