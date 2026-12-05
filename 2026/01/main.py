"""
Day 1: Dusty Shed

Find the three most common and three least common container ID numbers in the
warehouse inventory list and multiply each triplet together.

"""

import sys

def part1(data:str):
    """
    Get the three most common values.
    """
    with open(data, "r") as file:
        lines = file.readlines()
        nums = dict()
        for line in lines:
            num = int(line)
            nums[num] = nums.get(num, 0) + 1

        sorted_list = sorted(nums.items(), key=lambda item: item[1], reverse=True)[:3]
        result: int = 1
        for num, _ in sorted_list:
            result *= num

        print(result)
    return

def part2(data:str):
    """
    Get the three leas common values.
    """
    with open(data, "r") as file:
        lines = file.readlines()
        nums = dict()
        for line in lines:
            num = int(line)
            nums[num] = nums.get(num, 0) + 1

        sorted_list = sorted(nums.items(), key=lambda item: item[1])[:3]
        result: int = 1
        for num, _ in sorted_list:
            result *= num
        
        print(result)
    return

if __name__ == "__main__":
    if len(sys.argv) == 1:
        exit(1)

    print("part1: ", end="")
    part1(sys.argv[1])

    print("part2: ", end="")
    part2(sys.argv[1])
