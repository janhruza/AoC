import sys

def read_file(filename:str) -> list[str]:
    with open(filename, "r") as file:
        return file.readlines()

def part1(data:str) -> int:
    return 0

def part2(data:str) -> int:
    return 0

if __name__ == "__main__":
    if len(sys.argv) <= 1:
        sys.exit(1)

    # part 1
    print(f"part1: {part1(sys.argv[1])}")

    # part 2
    print(f"part2: {part2(sys.argv[1])}")