import util

PATTERN = "roygbv"
INITIAL_POSITION = "r"


def distance_matrix(pattern):
    matrix = []
    mapping = {c: i for i, c in enumerate(pattern)}

    for i, c1 in enumerate(pattern):
        r = []
        for j, c2 in enumerate(pattern):
            d = j - i
            r.append(d if d > 0 else len(pattern) + d)
        matrix.append(r)
    return matrix, mapping


def distance(program, matrix, mapping):
    p = list(program)
    total_distance = 0

    for i in range(len(p)):
        current_color = p[i]
        previous_color = p[i - 1] if i > 0 else INITIAL_POSITION
        d = matrix[mapping[previous_color]][mapping[current_color]]
        total_distance += d

    return total_distance


def rearrange(program, matrix, mapping):
    p = list(program)
    occurences = {c: p.count(c) for c in set(p)}

    available_colors = list(occurences.keys())

    current_row = matrix[mapping[INITIAL_POSITION]]

    arranged_colors = []

    while available_colors:
        ds = [current_row[mapping[c]] for c in available_colors]
        m_index = ds.index(max(ds))
        color = available_colors[m_index]
        arranged_colors.append(color)
        available_colors.remove(color)
        current_row = matrix[mapping[color]]

    arranged_program = ""
    for color in arranged_colors:
        arranged_program += color * occurences[color]

    return arranged_program


if __name__ == "__main__":
    input = util.read_input(2, is_test=False)
    matrix, mapping = distance_matrix(PATTERN)

    # Part 1
    solution_1 = distance(input[0], matrix, mapping)

    # Part 2
    rearranged_program = rearrange(input[0], matrix, mapping)
    solution_2 = distance(rearranged_program, matrix, mapping)

    util.pretty_print([solution_1, solution_2], "Day 2: Fulminating Farmland")
