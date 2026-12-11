"""
Day 11: Sprawling Warehouse

Execute a conditional accumulator assembly program forward (Part 1) and
invert its piecewise linear transformations via symbolic interval
back-propagation (Part 2) to count all integer inputs yielding 2026.
"""

import math
import sys
from dataclasses import dataclass

NEG_INF = -math.inf
POS_INF = math.inf


@dataclass(frozen=True)
class Instruction:
    kind: str  # "add" (acc + x) or "reflect" (x - acc)
    x: int
    cond_op: str | None = None  # "<" or ">"
    cond_y: int | None = None

    def apply(self, acc: int) -> int:
        if self.cond_op == "<" and not (acc < self.cond_y):
            return acc
        if self.cond_op == ">" and not (acc > self.cond_y):
            return acc
        return acc + self.x if self.kind == "add" else self.x - acc

    def invert_interval(self, low: float, high: float) -> tuple[float, float]:
        if self.kind == "add":
            return low - self.x, high - self.x
        return self.x - high, self.x - low


def parse_program(data: list[str]) -> list[Instruction]:
    instructions: list[Instruction] = []

    for line in data:
        line = line.strip()
        if not line:
            continue

        cond_op: str | None = None
        cond_y: int | None = None

        if " if " in line:
            expr_part, cond_part = line.split(" if ", maxsplit=1)
            _, cond_op, y_str = cond_part.split()
            cond_y = int(y_str)
        else:
            expr_part = line

        rhs = expr_part.split(" = ", maxsplit=1)[1]
        left, op, right = rhs.split()

        if left == "acc" and op == "+":
            instructions.append(Instruction("add", int(right), cond_op, cond_y))
        elif right == "acc" and op == "-":
            instructions.append(Instruction("reflect", int(left), cond_op, cond_y))
        else:
            raise ValueError(f"Unsupported instruction format: {line}")

    return instructions


def intersect_intervals(
    intervals: list[tuple[float, float]], bound_low: float, bound_high: float
) -> list[tuple[float, float]]:
    result: list[tuple[float, float]] = []
    for low, high in intervals:
        nl = max(low, bound_low)
        nh = min(high, bound_high)
        if nl <= nh:
            result.append((nl, nh))
    return result


def merge_intervals(intervals: list[tuple[float, float]]) -> list[tuple[float, float]]:
    if not intervals:
        return []
    sorted_iv = sorted(intervals)
    merged = [sorted_iv[0]]
    for low, high in sorted_iv[1:]:
        prev_low, prev_high = merged[-1]
        if low <= prev_high + 1:
            merged[-1] = (prev_low, max(prev_high, high))
        else:
            merged.append((low, high))
    return merged


def run_program(instructions: list[Instruction], initial_acc: int) -> int:
    acc = initial_acc
    for instr in instructions:
        acc = instr.apply(acc)
    return acc


def count_preimages(instructions: list[Instruction], target_output: int) -> int:
    intervals: list[tuple[float, float]] = [(target_output, target_output)]

    for instr in reversed(instructions):
        transformed = [instr.invert_interval(low, high) for low, high in intervals]

        if instr.cond_op is None:
            intervals = merge_intervals(transformed)
        elif instr.cond_op == "<":
            # Branch 1: condition acc < Y held -> acc <= Y - 1
            taken = intersect_intervals(transformed, NEG_INF, instr.cond_y - 1)
            # Branch 2: condition acc < Y failed -> acc >= Y (value unchanged)
            skipped = intersect_intervals(intervals, instr.cond_y, POS_INF)
            intervals = merge_intervals(taken + skipped)
        elif instr.cond_op == ">":
            # Branch 1: condition acc > Y held -> acc >= Y + 1
            taken = intersect_intervals(transformed, instr.cond_y + 1, POS_INF)
            # Branch 2: condition acc > Y failed -> acc <= Y (value unchanged)
            skipped = intersect_intervals(intervals, NEG_INF, instr.cond_y)
            intervals = merge_intervals(taken + skipped)

    total = 0
    for low, high in intervals:
        if math.isinf(low) or math.isinf(high):
            raise ValueError("Infinite set of valid input location IDs.")
        total += int(high) - int(low) + 1
    return total


def part1(data: list[str]) -> int:
    program = parse_program(data)
    return run_program(program, 2026)


def part2(data: list[str]) -> int:
    program = parse_program(data)
    return count_preimages(program, 2026)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("No argument passed.", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1], "r") as f:
        data = f.read().splitlines()

    print(f"part1: {part1(data)}")
    print(f"part2: {part2(data)}")