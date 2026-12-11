from aoc import AoC


def rev_calc(calc):
    # Represent the inverse as sign * acc + offset.
    if calc.startswith("acc + "):
        return (1, -int(calc.removeprefix("acc + ")))
    return (-1, int(calc.removesuffix(" - acc")))

def apply_calc(t, calc, condition=None):
    sign, offset = calc
    if sign == 1:
        left, right = t[0] + offset, t[1] + offset
    else:
        left, right = offset - t[1], offset - t[0]

    if condition is not None:
        operator, bound = condition
        if operator == "<":
            right = min(right, bound - 1)
        elif operator == "<=":
            right = min(right, bound)
        elif operator == ">":
            left = max(left, bound + 1)
        else:
            left = max(left, bound)

    if left > right:
        return None
    return (left, right)

def merge_intervals(intervals):
    merged = []

    for left, right in sorted(intervals):
        if merged and left <= merged[-1][1] + 1:
            previous_left, previous_right = merged[-1]
            merged[-1] = (previous_left, max(previous_right, right))
        else:
            merged.append((left, right))

    return merged

def reverse_search(software, item):
    options = [(item, item)]

    for instruction in software[::-1]:
        instruction = instruction.split(" if ")

        if len(instruction) >= 2:
            calc, condition = instruction
            c = rev_calc(calc)
            _, operator, bound = condition.split()
            bound = int(bound)
            a_1 = [apply_calc(opt, c, (operator, bound)) for opt in options]

            opposite = {"<": ">=", "<=": ">", ">": "<=", ">=": "<"}[operator]
            a_2 = [apply_calc(opt, (1, 0), (opposite, bound)) for opt in options]

            options = list(filter(lambda b: b != None, [*a_1, *a_2]))
        else:
            c = rev_calc(instruction[0])
            options = [apply_calc(opt, c) for opt in options]

        options = merge_intervals(options)

    id_count = 0
    for opt in options:
        if opt is None:
            continue

        id_count += opt[1] + 1 - opt[0]

    return id_count




def execute_instruction(instruction, acc):
    instruction = instruction.replace("acc", str(acc))

    instruction = instruction.split(" if ")
    if len(instruction) >= 2 and not eval(instruction[1]):
        return acc

    return eval(instruction[0])


def run(software, item):
    acc = item

    for instruction in software:
        acc = execute_instruction(instruction, acc)

    return acc


if __name__ == "__main__":
    aoc = AoC(day=11, title="Sprawling Warehouse", is_test=False)
    logistics_software = aoc.read_input(parse_line=lambda l: l.replace("acc = ", ""))

    # Part 1
    def solution_1():
        return run(logistics_software, 2026)

    # Part 2
    def solution_2():
        location_id_count = reverse_search(logistics_software, 2026)
        return location_id_count

    aoc.run([solution_1, solution_2])
