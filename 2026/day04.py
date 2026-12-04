from itertools import zip_longest

from aoc import AoC


def find_smallest_instruction(barcode):
    length = len(barcode)

    for instruction_size in range(1, length):
        chunks = [barcode[i : i + instruction_size] for i in range(0, length, instruction_size)]
        columns = [
            [char for char in column if char is not None]
            for column in zip_longest(*chunks)
        ]

        color_options_per_column = []
        for col in columns:
            c = set(col)
            c.discard("?")
            color_options_per_column.append(len(c))

        if all(option <= 1 for option in color_options_per_column):
            return instruction_size

    return length


if __name__ == "__main__":
    aoc = AoC(day=4, title="Perilous Pier")
    barcodes = aoc.read_input_lines(is_test=False)

    # Part 1: sum of required instructions
    solution_1 = sum(find_smallest_instruction(barcode) for barcode in barcodes)

    # Part 2: required instructions for the combined barcode
    solution_2 = find_smallest_instruction("".join(barcodes))

    aoc.pretty_print([solution_1, solution_2])
