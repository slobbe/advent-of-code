from pathlib import Path
from typing import Any

ROOT = Path(__file__).parent
INPUT_DIR = ROOT / "inputs"


def read_input_lines(day: int, is_test: bool = False) -> list[str]:
    file_ext = ".txt" if not is_test else ".test.txt"
    day_num = str(day).zfill(2)
    file_name = f"day{day_num}{file_ext}"
    path = INPUT_DIR / file_name

    return path.read_text(encoding="utf-8").rstrip("\n").splitlines()


def pretty_print(answers: list[Any], topic: str) -> None:
    year = ROOT.name
    width = 31
    print(f" Advent of Code {year} ".center(width, "*"))
    print(topic.center(width, " "))
    print(width * "*")
    for i, answer in enumerate(answers):
        print(f" Part {i + 1}:", answer)

    print(width * "*")
