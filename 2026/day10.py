from collections import deque
from heapq import heappop, heappush

from aoc import AoC


def parse_regions(all_regions):
    sep_idx = [i for i, value in enumerate(all_regions) if len(value) == 0]

    regions = []
    for i, j in enumerate(sep_idx):
        if i == 0:
            regions.append(all_regions[:j])
        elif i == len(sep_idx) - 1:
            regions.append(all_regions[sep_idx[i - 1] + 1 : j])
            regions.append(all_regions[j + 1 :])
        else:
            regions.append(all_regions[sep_idx[i - 1] + 1 : j])

    return regions


def find_robots(region):
    robots = []
    for i in range(1, len(region)):
        for j in range(1, len(region[0])):
            if region[i][j] == "@":
                robots.append((i, j))

    return robots


def shortest_path(robots, region):
    directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]

    def move(position, direction):
        row, col = position
        dr, dc = direction
        next_row, next_col = row + dr, col + dc
        if (
            0 <= next_row < len(region)
            and 0 <= next_col < len(region[0])
            and region[next_row][next_col] != "#"
        ):
            return (next_row, next_col)
        return position

    def grid_distances(start):
        distances = {start: 0}
        queue = deque([start])

        while queue:
            position = queue.popleft()
            for direction in directions:
                next_position = move(position, direction)
                if next_position in distances:
                    continue
                distances[next_position] = distances[position] + 1
                queue.append(next_position)

        return distances

    distance_tables: list[dict[tuple[int, int], int]] = []
    for robot in robots:
        reachable = grid_distances(robot)
        shelter = next(
            (
                position
                for position in reachable
                if region[position[0]][position[1]] == "S"
            ),
            None,
        )
        if shelter is None:
            return 0
        distance_tables.append(grid_distances(shelter))

    def estimate_remaining(positions: tuple[tuple[int, int], ...]) -> int:
        return max(
            (distance_tables[i][position] for i, position in enumerate(positions)),
            default=0,
        )

    start = tuple(robots)
    remaining = estimate_remaining(start)
    # Prefer a smaller remaining distance when estimated totals are equal.
    queue = [(remaining, remaining, 0, start)]
    best_steps = {start: 0}

    while queue:
        _, remaining, steps, positions = heappop(queue)
        if steps != best_steps[positions]:
            continue
        if remaining == 0:
            return steps

        next_steps = steps + 1
        for direction in directions:
            next_positions = tuple(move(position, direction) for position in positions)
            previous_steps = best_steps.get(next_positions)
            if previous_steps is not None and previous_steps <= next_steps:
                continue

            best_steps[next_positions] = next_steps
            remaining = estimate_remaining(next_positions)
            heappush(
                queue,
                (next_steps + remaining, remaining, next_steps, next_positions),
            )

    return 0


if __name__ == "__main__":
    aoc = AoC(day=10, title="Icy Expanse")
    all_regions = aoc.read_input(is_test=False, parse_line=list)
    regions = parse_regions(all_regions)

    # Part 1
    def solution_1():
        interference = 1
        for region in regions:
            robots = find_robots(region)
            min_instructions = [shortest_path([robot], region) for robot in robots]
            interference *= sum(min_instructions)

        return interference

    # Part 2
    def solution_2():
        interference = 1
        for region in regions:
            robots = find_robots(region)
            min_instructions = shortest_path(robots, region)
            interference *= min_instructions

        return interference

    aoc.run([solution_1, solution_2])
