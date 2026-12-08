"""
Day 8: Word Pass

Extend a seed string by appending reversed substrings of increasing length,
then trace target indices backward across quadratic block expansions to
extract passwords at massive offsets.

"""

import sys
import math

def reverse(data:str) -> str:
    substr = ""
    for c in reversed(data):
        substr += c

    return substr


def substring(data:str, start:int, end:int) -> str:
    if len(data) < end: return None

    substr = ""
    for i in range(start, end):
        substr += data[i]

    return substr


def new_string(old:str, n:int) -> str:
    substr = ""

    for i in range(n-1, (n+n) - 1):
        substr += old[i]

    return reverse(substr)


def char_at(seed: str, pos: int) -> str:
    seed_len = len(seed)

    while pos > seed_len:
        # Find smallest step n >= 1 such that seed_len + n*(n+1)//2 >= pos
        offset = pos - seed_len
        n = (math.isqrt(8 * offset - 7) + 1) // 2

        prev_len = seed_len + (n - 1) * n // 2
        k = pos - prev_len  # 1-based index inside the newly appended n-char block
        pos = 2 * n - k     # Map backward to source position before step n

    return seed[pos - 1]


def part1(data:list[str]) -> str:
    if len(data) < 3:
        return None

    # read inputs
    seed:str = data[0].split()[1]
    start:int = int(data[1].split()[2])
    length:int = int(data[2].split()[2])

    new_seed:str = seed + new_string(seed, 1)
    for i in range(2, start + length):
        new_seed = new_seed + new_string(new_seed, i)

    return substring(new_seed, start - 1, start+length - 1)

def part2(data:list[str]) -> str:
    if len(data) < 3:
        return None

    # read inputs + adjustments
    seed:str = data[0].split()[1]
    start:int = int(data[1].split()[2]) + 100000000000000
    length:int = int(data[2].split()[2])

    return "".join(char_at(seed, start + i) for i in range(length))


if __name__ == "__main__":
    # args check
    if len(sys.argv) <= 1:
        print("No args passed.", file=sys.stderr)
        sys.exit(1)

    # get the input data
    data = []
    with open(sys.argv[1], "r") as file:
        data = file.read().splitlines()

    # final output
    print(f"part1: {part1(data)}")
    print(f"file2: {part2(data)}")