import math

from aoc import AoC


def sort_ids_by_frequency(ids):
    ids_by_frequency = sorted(set(ids), key=lambda i: ids.count(i), reverse=True)

    return list(map(int, ids_by_frequency))


if __name__ == "__main__":
    aoc = AoC(day=1, title="Dusty Shed")
    container_ids = aoc.read_input(is_test=False)

    # Part 1: the three most common ids
    def solution_1():
        ids_by_frequency = sort_ids_by_frequency(container_ids)
        return math.prod(ids_by_frequency[0:3])

    # Part 2: the three least common ids
    def solution_2():
        ids_by_frequency = sort_ids_by_frequency(container_ids)
        return math.prod(ids_by_frequency[-3:])

    aoc.run([solution_1, solution_2])
