from fractions import Fraction

from aoc import AoC


def parse_instruction(instruction):
    if "at" in instruction:
        location, coordinate = instruction.split("is at")
        location = location.strip()
        coordinate = tuple(map(int, coordinate.strip().split(",")))

        return [(location, "AT", coordinate)]

    if "between" in instruction:
        location, boundaries = instruction.split("is between")
        location = location.strip()

        left_location, right_location = [b.strip() for b in boundaries.split("and")]

        return [
            (location, "BETWEEN", (left_location, right_location)),
            (left_location, "ENDPOINT", (location, right_location)),
            (right_location, "ENDPOINT", (location, left_location)),
        ]

    if "from" in instruction:
        location, reference = instruction.split("is")
        location = location.strip()

        delta, ref_location = [r.strip() for r in reference.split("from")]

        delta = tuple(map(int, delta.strip().split(",")))
        delta_rev = (-delta[0], -delta[1])

        return [
            (location, "DELTA", (ref_location, delta)),
            (ref_location, "DELTA", (location, delta_rev)),
        ]

    return [("", "_NONE_", (0, 0))]


def relevant_instructions(location, instructions):
    return [
        item
        for instr in instructions
        if location in instr.split(" ")
        for item in parse_instruction(instr)
    ]


def try_resolve(unresolved, known_locations, instructions):
    new_unresolved = []
    new_resolved = []
    for instr in unresolved:
        if instr[1] == "AT":
            known_locations[instr[0]] = instr[2]
            new_resolved.append(instr)

        if instr[1] == "DELTA":
            l, d = instr[2]
            if l in known_locations:
                k_x, k_y = known_locations[l]
                known_locations[instr[0]] = (k_x + d[0], k_y + d[1])
                new_resolved.append(instr)
            else:
                relevant_new_instr = relevant_instructions(instr[2][0], instructions)
                new_unresolved.extend(relevant_new_instr)

        if instr[1] == "BETWEEN":
            l, r = instr[2]
            if l in known_locations and r in known_locations:
                l_x, l_y = known_locations[l]
                r_x, r_y = known_locations[r]

                new_x = (l_x + r_x) // 2
                new_y = (l_y + r_y) // 2
                known_locations[instr[0]] = (new_x, new_y)
                new_resolved.append(instr)
            else:
                for dependency in (l, r):
                    if dependency not in known_locations:
                        new_unresolved.extend(
                            relevant_instructions(dependency, instructions)
                        )
        if instr[1] == "ENDPOINT":
            midpoint, other = instr[2]

            if midpoint in known_locations and other in known_locations:
                m_x, m_y = known_locations[midpoint]
                o_x, o_y = known_locations[other]
                known_locations[instr[0]] = (
                    2 * m_x - o_x,
                    2 * m_y - o_y,
                )
                new_resolved.append(instr)
            else:
                for dependency in (midpoint, other):
                    if dependency not in known_locations:
                        new_unresolved.extend(
                            relevant_instructions(dependency, instructions)
                        )

    return new_unresolved, new_resolved


def location(start, instructions):
    start_instr = relevant_instructions(start, instructions)

    known_locations = {}
    unresolved = set(start_instr)

    while len(unresolved) > 0:
        if start in known_locations:
            return known_locations[start]

        new_unresolved, new_resolved = try_resolve(
            unresolved, known_locations, instructions
        )

        discovered = set(new_unresolved) - unresolved

        if not new_resolved and not discovered:
            raise ValueError(
                f"Cannot resolve location {start}\n"
                f"Known: {known_locations}\n"
                f"Unresolved: {sorted(unresolved)}"
            )

        unresolved.difference_update(new_resolved)
        unresolved.update(discovered)

    if start in known_locations:
        return known_locations[start]
    else:
        raise ValueError(f"Start location {start} not found")


def build_matrix(instructions):
    parsed = []

    for instruction in instructions:
        name, relation = instruction.split(" is ", 1)

        if relation.startswith("at "):
            coordinate = tuple(map(int, relation[3:].split(",")))
            parsed.append((name, "AT", coordinate))

        elif relation.startswith("between "):
            left, right = relation[8:].split(" and ")
            parsed.append((name, "BETWEEN", (left, right)))

        else:
            delta, reference = relation.split(" from ")
            delta = tuple(map(int, delta.split(",")))
            parsed.append((name, "DELTA", (reference, delta)))

    names = set()

    for name, kind, data in parsed:
        names.add(name)

        if kind == "DELTA":
            names.add(data[0])
        elif kind == "BETWEEN":
            names.update(data)

    column_index = {name: index for index, name in enumerate(sorted(names))}

    matrix = []
    rhs = []

    for name, kind, data in parsed:
        row = [0] * len(column_index)

        if kind == "AT":
            # A = coordinate
            row[column_index[name]] += 1
            coordinate = data

        elif kind == "DELTA":
            # A - B = delta
            reference, delta = data
            row[column_index[name]] += 1
            row[column_index[reference]] -= 1
            coordinate = delta

        elif kind == "BETWEEN":
            # 2*A - B - C = 0
            left, right = data
            row[column_index[name]] += 2
            row[column_index[left]] -= 1
            row[column_index[right]] -= 1
            coordinate = (0, 0)

        matrix.append(row)
        rhs.append(list(coordinate))

    return matrix, rhs, column_index


def eliminate(augmented):
    rows = [[Fraction(value) for value in row] for row in augmented]
    variable_count = len(rows[0]) - 2
    pivot_row = 0
    pivots = {}

    for column in range(variable_count):
        # Find a nonzero coefficient at or below the current row.
        candidate = next(
            (
                index
                for index in range(pivot_row, len(rows))
                if rows[index][column] != 0
            ),
            None,
        )

        if candidate is None:
            continue

        rows[pivot_row], rows[candidate] = (
            rows[candidate],
            rows[pivot_row],
        )

        # Make the pivot coefficient equal to 1.
        divisor = rows[pivot_row][column]
        rows[pivot_row] = [value / divisor for value in rows[pivot_row]]

        # Remove this variable from every other row.
        for index in range(len(rows)):
            if index == pivot_row:
                continue

            factor = rows[index][column]
            if factor == 0:
                continue

            rows[index] = [
                value - factor * pivot_value
                for value, pivot_value in zip(rows[index], rows[pivot_row])
            ]

        pivots[column] = pivot_row
        pivot_row += 1

        if pivot_row == len(rows):
            break

    for row in rows:
        if all(value == 0 for value in row[:variable_count]):
            if row[-2] != 0 or row[-1] != 0:
                raise ValueError("The instructions contradict each other")

    return rows, pivots


if __name__ == "__main__":
    aoc = AoC(day=7, title="Lava Flows")
    location_instructions = aoc.read_input(is_test=False)

    # Part 1
    def solution_1():
        shovel_location = location("SHOVEL", location_instructions)
        return ",".join(str(x) for x in shovel_location)

    # Part 2
    def solution_2():
        matrix, rhs, column_index = build_matrix(location_instructions)

        augmented = [row + coordinate for row, coordinate in zip(matrix, rhs)]

        reduced, pivots = eliminate(augmented)

        target_column = column_index["X"]

        if target_column not in pivots:
            raise ValueError("X is not uniquely determined")

        target_row = reduced[pivots[target_column]]
        variable_count = len(column_index)

        if any(
            target_row[column] != 0
            for column in range(variable_count)
            if column != target_column
        ):
            raise ValueError("X still depends on unknown locations")

        x, y = target_row[-2:]
        return f"{x},{y}"

    aoc.run([solution_1, solution_2])
