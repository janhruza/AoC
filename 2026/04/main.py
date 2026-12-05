"""
Day 4: Perilous Pier

Figure out the fewest number of instructions required to reprint each barcode in the list.
What is the total number of required instructions?

"""

import sys

def min_instructions(line: str) -> int:
    n = len(line)
    for L in range(1, n + 1):
        pattern = [None] * L  # Reset the pattern for each candidate period L
        for i, ch in enumerate(line):
            if ch == "?":
                continue
            pos = i % L
            if pattern[pos] is None:
                pattern[pos] = ch
            elif pattern[pos] != ch:
                break
        else:
            return L
    return n


def part1(data:list[str]) -> int:
    count = 0

    for line in data:
        count += min_instructions(line)

    return count

def part2(data:list[str]) -> int:
    text = "".join(data)
    count = min_instructions(text)
    return count

if __name__ == "__main__":
    # check the required arguments
    if len(sys.argv) <= 1:
        print("No input file provided.", file=sys.stderr)
        sys.exit(1)

    # read the input data
    data = []
    with open(sys.argv[1], "r") as file:
        data = file.read().splitlines()

    # final output
    print(f"part1: {part1(data)}")
    print(f"part2: {part2(data)}")