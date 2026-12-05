"""
Day 5: Rhythmic Factory

Find all unique numbers reachable on a fancy microwave display within
at most three button presses starting from zero.

"""

import sys
import re

def process_button(val: int, btn: str) -> int:
    if btn == "oct":
        return int(oct(val)[2:])
    if btn == "bksp":
        return val // 10

    # [A] - append digits
    if re.fullmatch(r"\d+", btn):
        return int(btn) if val == 0 else int(str(val) + btn)

    # [*A] or [/A] - multiply or integer divide
    m = re.fullmatch(r"([*/])(\d+)", btn)
    if m:
        op, a = m.group(1), int(m.group(2))
        return val * a if op == "*" else val // a

    # [A->B] - replace digits
    m = re.fullmatch(r"(\d+)->(\d+)", btn)
    if m:
        a, b = m.group(1), m.group(2)
        return int(str(val).replace(a, b))

    raise ValueError(f"Unknown button: {btn}")

def part1(data:str) -> int:
    buttons = re.findall(r"\[([^\]]+)\]", data)
    numbers = {0}

    for _ in range(3):
        for val in list(numbers):
            for btn in buttons:
                numbers.add(process_button(val, btn))

    return sum(numbers)

def part2(data: str) -> int:
    buttons = re.findall(r"\[([^\]]+)\]", data)
    numbers = {0}

    while True:
        prev_len = len(numbers)
        for val in list(numbers):
            for btn in buttons:
                result = process_button(val, btn)
                if result <= 9999:
                    numbers.add(result)

        # Pokud v tomto kole nepřibylo žádné nové číslo, máme hotovo
        if len(numbers) == prev_len:
            break

    return sum(numbers)

if __name__ == "__main__":
    if len(sys.argv) <= 1:
        print("No arguments passed.", file=sys.stderr)
        sys.exit(1)

    data:str = ""
    with open(sys.argv[1], "r") as file:
        data = file.read()

    # final output
    print(f"part1: {part1(data)}")
    print(f"part2: {part2(data)}")