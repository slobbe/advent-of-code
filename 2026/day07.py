from math import gcd

from aoc import AoC


def eliminate(augmented):
    """Use fraction-free Gauss–Jordan elimination with Bareiss updates."""
    rows = [row[:] for row in augmented]
    variable_count = len(rows[0]) - 2
    pivot_row = 0
    previous_pivot = 1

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

        pivot = rows[pivot_row][column]
        for index, row in enumerate(rows):
            if index == pivot_row:
                continue

            factor = row[column]
            # Even zero-factor rows must be scaled to preserve exact division.
            for entry in range(len(row)):
                if entry == column:
                    continue
                numerator = pivot * row[entry] - factor * rows[pivot_row][entry]
                row[entry] = numerator // previous_pivot
            row[column] = 0

        previous_pivot = pivot
        pivot_row += 1

        if pivot_row == len(rows):
            break

    for row in rows:
        if all(value == 0 for value in row[:variable_count]):
            if row[-2] != 0 or row[-1] != 0:
                raise ValueError("The instructions contradict each other")

        divisor = gcd(*row)
        if divisor:
            row[:] = [value // divisor for value in row]

    return rows


def instruction_parser(instruction):
    """Return location coefficients and the x/y right-hand side."""
    lhs, relation = instruction.split(" is ", 1)
    lhs = lhs.strip()

    if relation.startswith("at "):
        return {lhs: 1}, tuple(map(int, relation[3:].split(",")))

    if relation.startswith("between "):
        left, right = relation[8:].split(" and ")
        coefficients = {lhs: 2}
        for label in (left.strip(), right.strip()):
            coefficients[label] = coefficients.get(label, 0) - 1
        rhs = (0, 0)
    else:
        delta, reference = relation.split(" from ")
        coefficients = {lhs: 1}
        reference = reference.strip()
        coefficients[reference] = coefficients.get(reference, 0) - 1
        rhs = tuple(map(int, delta.split(",")))

    return {
        label: coefficient
        for label, coefficient in coefficients.items()
        if coefficient != 0
    }, rhs


def simple_reduce(instructions, known_locations):
    aliases = {}

    def canonical(label):
        while label in aliases:
            label = aliases[label]
        return label

    while True:
        previous_known = known_locations.copy()

        # Preserve original labels while keeping alias chains short.
        for label in aliases:
            aliases[label] = canonical(label)

        for label, coordinate in list(known_locations.items()):
            representative = canonical(label)
            if (
                representative in known_locations
                and known_locations[representative] != coordinate
            ):
                raise ValueError("The instructions contradict each other")
            known_locations[representative] = coordinate

        for label, representative in aliases.items():
            if representative in known_locations:
                coordinate = known_locations[representative]
                if label in known_locations and known_locations[label] != coordinate:
                    raise ValueError("The instructions contradict each other")
                known_locations[label] = coordinate

        reduced_instr = []
        seen = set()

        for original_coefficients, original_rhs in instructions:
            coefficients = {}
            rhs_x, rhs_y = original_rhs
            for label, coefficient in original_coefficients.items():
                label = canonical(label)
                if label in known_locations:
                    x, y = known_locations[label]
                    rhs_x -= coefficient * x
                    rhs_y -= coefficient * y
                else:
                    coefficients[label] = coefficients.get(label, 0) + coefficient

            coefficients = {
                label: coefficient
                for label, coefficient in coefficients.items()
                if coefficient != 0
            }
            rhs = (rhs_x, rhs_y)

            if not coefficients:
                if rhs != (0, 0):
                    raise ValueError("The instructions contradict each other")
                continue

            if len(coefficients) == 1:
                label, coefficient = next(iter(coefficients.items()))
                coordinate = (rhs[0] // coefficient, rhs[1] // coefficient)
                if label in known_locations and known_locations[label] != coordinate:
                    raise ValueError("The instructions contradict each other")
                known_locations[label] = coordinate
                continue

            if len(coefficients) == 2 and rhs == (0, 0):
                left, right = sorted(coefficients)
                if coefficients[left] == -coefficients[right]:
                    aliases[right] = left
                    continue

            key = (tuple(sorted(coefficients.items())), rhs)
            if key not in seen:
                seen.add(key)
                reduced_instr.append((coefficients, rhs))

        if reduced_instr == instructions and known_locations == previous_known:
            alias_instructions = [
                ({label: 1, canonical(label): -1}, (0, 0))
                for label in sorted(aliases)
                if label not in known_locations
            ]
            return reduced_instr + alias_instructions, known_locations

        instructions = reduced_instr


def complex_reduce(instructions, known_locations):
    if not instructions:
        return instructions, known_locations

    labels = sorted({label for coefficients, _ in instructions for label in coefficients})
    augmented = [
        [coefficients.get(label, 0) for label in labels] + list(rhs)
        for coefficients, rhs in instructions
    ]
    reduced = eliminate(augmented)

    reduced_instructions = []
    for row in reduced:
        coefficients = {
            label: row[column]
            for column, label in enumerate(labels)
            if row[column] != 0
        }
        coordinate = tuple(row[-2:])

        if not coefficients:
            continue

        if len(coefficients) == 1:
            label, coefficient = next(iter(coefficients.items()))
            if all(value % coefficient == 0 for value in coordinate):
                coordinate = tuple(value // coefficient for value in coordinate)
                if label in known_locations and known_locations[label] != coordinate:
                    raise ValueError("The instructions contradict each other")
                known_locations[label] = coordinate
                continue

        # Keep non-integer coordinates as equations instead of rounding them.
        reduced_instructions.append((coefficients, coordinate))

    return reduced_instructions, known_locations


def location(start, instructions):
    parsed = [instruction_parser(instruction) for instruction in instructions]
    remaining, known = simple_reduce(parsed, {})

    if start not in known:
        remaining, known = complex_reduce(remaining, known)

    if start not in known:
        raise ValueError(f"Location {start} has no uniquely determined integer coordinate")

    return known[start]


if __name__ == "__main__":
    aoc = AoC(day=7, title="Lava Flows")
    location_instructions = aoc.read_input(is_test=False)

    # Part 1
    def solution_1():
        coordinate = location("SHOVEL", location_instructions)
        return f"{coordinate[0]},{coordinate[1]}"

    # Part 2
    def solution_2():
        coordinate = location("X", location_instructions)
        return f"{coordinate[0]},{coordinate[1]}"

    aoc.run([solution_1, solution_2])
