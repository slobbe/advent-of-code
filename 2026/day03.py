from aoc import AoC


def has_square(tree_1, tree_2, tree_map):
    if tree_map[tree_1[0]][tree_1[1]] != "#":
        return False
    if tree_map[tree_2[0]][tree_2[1]] != "#":
        return False

    delta = (tree_2[0] - tree_1[0], tree_2[1] - tree_1[1])

    if delta[1] == 0:
        return False

    tree_3 = (tree_2[0] + delta[1], tree_2[1] - delta[0])
    if (
        tree_3[0] >= len(tree_map)
        or tree_3[0] < 0
        or tree_3[1] >= len(tree_map[0])
        or tree_3[1] < 0
    ):
        return False
    if tree_map[tree_3[0]][tree_3[1]] != "#":
        return False

    tree_4 = (tree_1[0] + delta[1], tree_1[1] - delta[0])
    if (
        tree_4[0] >= len(tree_map)
        or tree_4[0] < 0
        or tree_4[1] >= len(tree_map[0])
        or tree_4[1] < 0
    ):
        return False
    if tree_map[tree_4[0]][tree_4[1]] != "#":
        return False

    return True


def find_candidate_trees(tree_1, tree_map, grid_aligned):
    if tree_map[tree_1[0]][tree_1[1]] != "#":
        return []

    positions = []
    for i, tree_row in enumerate(tree_map):
        if i < tree_1[0]:
            continue
        if grid_aligned and i > tree_1[0]:
            break

        for j, tree in enumerate(tree_row):
            if j <= tree_1[1]:
                continue

            if tree != "#":
                continue

            positions.append((i, j))

    return positions


def count_tree_squares(tree_map, grid_aligned):
    count = 0

    for i, tree_row in enumerate(tree_map):
        for j, tree in enumerate(tree_row):
            if tree == "#":
                tree_1 = (i, j)
                candidate_trees = find_candidate_trees(tree_1, tree_map, grid_aligned)
                if candidate_trees:
                    for tree_2 in candidate_trees:
                        if has_square(tree_1, tree_2, tree_map):
                            count += 1

    return count


if __name__ == "__main__":
    aoc = AoC(day=3, title="Foggy Forest")
    tree_map = aoc.read_input(is_test=False, parse_line=list)

    # Part 1: grid-aligned squares
    def solution_1():
        return count_tree_squares(tree_map, True)

    # Part 2: grid-aligned squares + rotated squares
    def solution_2():
        return count_tree_squares(tree_map, False)

    aoc.run([solution_1, solution_2])
