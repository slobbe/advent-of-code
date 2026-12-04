import os
import sys
from collections.abc import Callable
from pathlib import Path
from time import perf_counter
from typing import Any

ROOT = Path(__file__).parent
INPUT_DIR = ROOT / "inputs"


class AoC:
    def __init__(self, day: int, title: str) -> None:
        self.day = day
        self.title = title

    def read_input(self, is_test: bool = False) -> list[str]:
        file_ext = ".txt" if not is_test else ".test.txt"
        day_num = str(self.day).zfill(2)
        file_name = f"day{day_num}{file_ext}"
        path = INPUT_DIR / file_name

        return path.read_text(encoding="utf-8").rstrip("\n").splitlines()

    def run(self, solutions: list[Callable[[], Any]]) -> None:
        year = ROOT.name
        width = 42
        use_color = sys.stdout.isatty() and "NO_COLOR" not in os.environ
        green = "\033[32m" if use_color else ""
        red = "\033[31m" if use_color else ""
        gold = "\033[33m" if use_color else ""
        reset = "\033[0m" if use_color else ""

        print(f"{green}{width * '*'}{reset}")
        print(f"{gold}    *{reset}")
        print(f"{green}   / \\{reset}")
        print(f"{green}  /   \\{reset}    {red}ADVENT OF CODE {year}{reset}")
        print(f"{green} /_____\\{reset}   Day {self.day}: {self.title}")
        print(f"{green}   | |{reset}")
        print()
        for i, solve in enumerate(solutions, start=1):
            started_at = perf_counter()
            answer = solve()
            elapsed = perf_counter() - started_at
            print(f" Part {i}  ->  {gold}{answer}{reset}  ({elapsed:.3f} s)")
        print(f"{green}{width * '*'}{reset}")
