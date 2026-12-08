from math import isqrt

from aoc import AoC


def naive_password(step, seed, start, length):
    if len(seed) >= start + length - step:
        return seed[start - step : start - step + length]

    substring = seed[:step]

    new_seed = seed[1:] + substring[::-1]

    return naive_password(step + 1, new_seed, start, length)


def calc_password(seed, start, length):
    password = ""

    for idx in range(start, start + length):
        idx_in_seed = find_seed_index(idx, seed)
        char = seed[idx_in_seed]
        password += char

    return password


def find_seed_index(position, seed):
    distance = position - len(seed)

    if distance <= 0:
        return position - 1

    added_at_step = (isqrt(8 * distance + 1) - 1) // 2
    if added_at_step * (added_at_step + 1) // 2 < distance:
        added_at_step += 1

    position_in_triangle = position - (
        ((added_at_step - 1) * added_at_step // 2) + len(seed)
    )
    previous_position = (added_at_step - 1) + (added_at_step - position_in_triangle + 1)

    return find_seed_index(previous_position, seed)


if __name__ == "__main__":
    aoc = AoC(day=8, title="Word Press")
    parameters = aoc.read_input(is_test=False, parse_line=lambda l: l.split(": ")[-1])

    # Part 1
    def solution_1():
        seed, start, length = parameters
        start = int(start)
        length = int(length)

        password = calc_password(seed, start, length)

        return password

    # Part 2
    def solution_2():
        seed, start, length = parameters
        start = int(start) + 100_000_000_000_000
        length = int(length)

        password = calc_password(seed, start, length)

        return password

    aoc.run([solution_1, solution_2])
