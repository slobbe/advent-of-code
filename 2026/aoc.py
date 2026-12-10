import os
import sys
from collections.abc import Callable
from pathlib import Path
from time import perf_counter
from typing import Any

ROOT = Path(__file__).parent
INPUT_DIR = ROOT / "inputs"


class AoC:
    """Read puzzle input and run, time, and print each solution."""

    def __init__(self, day: int, title: str, is_test: bool = False) -> None:
        """Initialize with the day number and title of the puzzle."""
        self.day = day
        self.title = title
        self.is_test = is_test

    def read_input[T](
        self, *, parse_line: Callable[[str], T] | None = None
    ) -> list[str] | list[T]:
        """Read lines as strings, or apply `parse_line` to each line.

        Use `is_test=True` for example input. Use `parse_line=int` for numbers,
        `parse_line=list` for character grids, or
        `parse_line=lambda line: [int(c) for c in line]` for digit grids.
        """
        file_ext = ".txt" if not self.is_test else ".test.txt"
        day_num = str(self.day).zfill(2)
        file_name = f"day{day_num}{file_ext}"
        path = INPUT_DIR / file_name

        lines = path.read_text(encoding="utf-8").rstrip("\n").splitlines()
        if parse_line is None:
            return lines
        return [parse_line(line) for line in lines]

    def run(self, solutions: list[Callable[[], Any]]) -> None:
        """Call zero-argument solutions in order and print answers and elapsed times.

        Timings exclude printing and setup outside the solution functions.
        """
        year = ROOT.name
        width = 42
        use_color = sys.stdout.isatty() and "NO_COLOR" not in os.environ
        green = "\033[32m" if use_color else ""
        red = "\033[31m" if use_color else ""
        gold = "\033[33m" if use_color else ""
        reset = "\033[0m" if use_color else ""

        answers = []
        for i, solve in enumerate(solutions, start=1):
            started_at = perf_counter()
            answer = solve()
            elapsed = perf_counter() - started_at

            answers.append([answer, elapsed])

        max_answer = max([len(str(a)) for a, _ in answers])

        print(f"{green}{width * '*'}{reset}")
        print(f"{gold}    *{reset}")
        print(f"{green}   / \\{reset}     {red}ADVENT OF CODE {year}{reset}")
        print(f"{green}  /   \\{reset}    Day {self.day}: {self.title}")
        print(f"{green} /_____\\{reset}")
        print(f"{green}   | |{reset}")
        print()
        for i, (answer, elapsed) in enumerate(answers, start=1):
            answer_str = str(answer).rjust(max_answer)
            answer_display = (
                f"[ {answer_str} ]" if self.is_test else f"{gold}{answer_str}{reset}"
            )
            print(f" Part {i}  ->  {answer_display}  ({elapsed:.3f} s)")
        print(f"{green}{width * '*'}{reset}")
