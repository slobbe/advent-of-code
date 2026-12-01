import math
import util

def ids_by_occurrence(ids):
    unique_ids = list(set(ids))
    sorted_ids = sorted(unique_ids, key=lambda id: ids.count(id), reverse=True)

    return list(map(int, sorted_ids))

if __name__ == "__main__":
    input = util.read_input(1, is_test=False)

    id_occurrences = ids_by_occurrence(input)

    # Part 1: the three most common ids
    solution_1 = math.prod(id_occurrences[0:3])

    # Part 2: the three least common ids
    solution_2 = math.prod(id_occurrences[-3:])

    util.pretty_print([solution_1, solution_2], "Day 1: Dusty Shed")
