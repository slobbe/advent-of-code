# Advent of Code 2026

My Python solutions to [Advent of Code 2026](https://adventofcode.com/2026).

## Requirements

- Python 3.12 or later.
- No third-party packages are required.

## Run a solution

From the repository root:

1. Create the `2026/inputs/` directory.
2. Save your puzzle input as `2026/inputs/day01.txt`.
3. Run the solution:

   ```sh
   python3 2026/day01.py
   ```

Use the matching day number for other solutions.
Each script prints the answer and elapsed time for each part.
`AoC.run` takes zero-argument functions and times each call.
The timings exclude input reading and shared setup before the calls.

## Files

- `dayNN.py`: solution for day `NN`.
- `inputs/dayNN.txt`: personal puzzle input.
- `inputs/dayNN.test.txt`: example input.
- `aoc.py`: helpers to read inputs and print answers.

Input files are excluded from Git.

To use example input, set `is_test=True` in the script's
`aoc.read_input(...)` call.
