from aoc import AoC
from collections import deque

def board_printing_duration(board):
    base_print_time_ms = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13
    }

    def position_factor(position):
        base = 1
        top_factor = position[0]
        left_factor = position[1] * 1_000

        return base + top_factor + left_factor

    total_ms = 0

    for i in range(len(board)):
        for j, trace in enumerate(board[i]):
            if trace in base_print_time_ms.keys():
                total_ms += base_print_time_ms[trace] * position_factor((i, j))

    return total_ms


def possible_traces(position, board):
    row, column = position
    if not (0 <= row < len(board) and 0 <= column < len(board[0])):
        raise IndexError("position out of bounds")

    if board[row][column] != ".":
        raise ValueError("position is not empty")

    directions = {
        "L": {(-1, 0), (0, 1)},
        "J": {(-1, 0), (0, -1)},
        "7": {(1, 0), (0, -1)},
        "F": {(1, 0), (0, 1)},
        "|": {(-1, 0), (1, 0)},
        "-": {(0, -1), (0, 1)},
    }
    possibilities = set(directions)

    for row_step, column_step in (
        (-1, 0), (1, 0), (0, -1), (0, 1)
    ):
        next_row = row + row_step
        next_column = column + column_step
        neighbor = (
            board[next_row][next_column]
            if 0 <= next_row < len(board) and 0 <= next_column < len(board[0])
            else "#"
        )

        if neighbor == ".":
            continue

        direction = (row_step, column_step)
        opposite = (-row_step, -column_step)
        neighbor_connects = opposite in directions.get(neighbor, set())

        possibilities = {
            trace
            for trace in possibilities
            if (direction in directions[trace]) == neighbor_connects
        }

    return possibilities


def fill_forced_traces(board):
    repaired_board = [row.copy() for row in board]

    had_replacements = True
    while had_replacements:
        had_replacements = False

        for row, line in enumerate(repaired_board):
            for column, trace in enumerate(line):
                if trace != ".":
                    continue

                traces = possible_traces((row, column), repaired_board)

                if not traces:
                    raise ValueError(
                        f"No valid trace at {(row, column)}"
                    )

                if len(traces) == 1:
                    repaired_board[row][column] = next(iter(traces))
                    had_replacements = True

    return repaired_board


def connection_graph(board):
    directions = {
        "L": ((-1, 0), (0, 1)),
        "J": ((-1, 0), (0, -1)),
        "7": ((1, 0), (0, -1)),
        "F": ((1, 0), (0, 1)),
        "|": ((-1, 0), (1, 0)),
        "-": ((0, -1), (0, 1)),
    }
    all_directions = ((-1, 0), (1, 0), (0, -1), (0, 1))
    height, width = len(board), len(board[0])

    def neighbor(position, direction):
        return position[0] + direction[0], position[1] + direction[1]

    def opposite(direction):
        return -direction[0], -direction[1]

    def cell(position):
        row, column = position
        if 0 <= row < height and 0 <= column < width:
            return board[row][column]
        return "#"

    graph = {}
    fixed_positions = set()

    for row, line in enumerate(board):
        for column, trace in enumerate(line):
            position = (row, column)
            if trace == ".":
                graph[position] = {}
            elif trace in directions:
                fixed_positions.add(position)

                for direction in directions[trace]:
                    next_trace = cell(neighbor(position, direction))
                    if next_trace != "." and opposite(direction) not in directions.get(next_trace, ()):
                        raise ValueError(
                            f"Invalid fixed connection at {position}"
                        )
            elif trace != "#":
                raise ValueError(f"Unknown trace {trace!r} at {position}")

    covered = set()

    for start, edges in graph.items():
        for exit_direction in all_directions:
            position = neighbor(start, exit_direction)
            entry_direction = opposite(exit_direction)
            trace = cell(position)

            # An empty neighbor can connect directly. A fixed neighbor
            # must have an opening toward the starting cell.
            if trace != "." and entry_direction not in directions.get(trace, ()):
                continue

            chain = []

            while trace != ".":
                row, column = position
                chain.append((row, column, trace))
                covered.add(position)

                onward = next(
                    direction
                    for direction in directions[trace]
                    if direction != entry_direction
                )
                position = neighbor(position, onward)
                entry_direction = opposite(onward)
                trace = cell(position)

            edges[exit_direction] = {
                "target": position,
                "entry": entry_direction,
                "cells": tuple(chain),
            }

    # Fixed-only cycles have no empty endpoint, so they do not appear
    # among the graph edges. Return them separately.
    fixed_cycles = []
    remaining = fixed_positions - covered

    while remaining:
        start = min(remaining)
        position = start
        direction = directions[cell(start)][0]
        cycle = []

        while True:
            row, column = position
            cycle.append((row, column, cell(position)))
            remaining.remove(position)

            position = neighbor(position, direction)
            if position == start:
                break

            entry_direction = opposite(direction)
            direction = next(
                step
                for step in directions[cell(position)]
                if step != entry_direction
            )

        fixed_cycles.append(tuple(cycle))

    return graph, fixed_cycles


def find_single_circuit(board):
    graph, fixed_cycles = connection_graph(board)

    if fixed_cycles:
        if graph or len(fixed_cycles) != 1:
            return None
        return [line.copy() for line in board]

    if not graph:
        return [line.copy() for line in board]

    directions = {
        "L": frozenset(((-1, 0), (0, 1))),
        "J": frozenset(((-1, 0), (0, -1))),
        "7": frozenset(((1, 0), (0, -1))),
        "F": frozenset(((1, 0), (0, 1))),
        "|": frozenset(((-1, 0), (1, 0))),
        "-": frozenset(((0, -1), (0, 1))),
    }

    # Domains contain only static candidates. Propagation narrows them.
    domains = {}
    for position, edges in graph.items():
        mandatory = {
            port for port, edge in edges.items() if edge["cells"]
        }

        domains[position] = frozenset(
            trace
            for trace, ports in directions.items()
            if ports.issubset(edges)
            and mandatory.issubset(ports)
            and all(
                (port in ports) == (edge["entry"] in ports)
                for port, edge in edges.items()
                if edge["target"] == position
            )
        )

        if not domains[position]:
            return None

    # Store only changed domains, not a full board per search state.
    trail = []

    def connections_valid():
        possible = {position: set() for position in graph}
        forced = {position: set() for position in graph}
        forced_degree = dict.fromkeys(graph, 0)

        for position, edges in graph.items():
            candidates = domains[position]

            for port, edge in edges.items():
                target = edge["target"]

                if any(port in directions[trace] for trace in candidates):
                    possible[position].add(target)

                if all(port in directions[trace] for trace in candidates):
                    forced[position].add(target)
                    # Count ports, not neighbors: parallel edges and
                    # self-loops can contribute two connections.
                    forced_degree[position] += 1

        # No complete find_single_circuit can cross disconnected components.
        start = next(iter(graph))
        reached = {start}
        pending = [start]

        while pending:
            position = pending.pop()
            for target in possible[position]:
                if target not in reached:
                    reached.add(target)
                    pending.append(target)

        if len(reached) != len(graph):
            return False

        # A forced cycle cannot later connect to the remaining nodes.
        remaining = set(graph)

        while remaining:
            start = remaining.pop()
            component = {start}
            pending = [start]

            while pending:
                position = pending.pop()
                for target in forced[position]:
                    if target in remaining:
                        remaining.remove(target)
                        component.add(target)
                        pending.append(target)

            if (
                len(component) < len(graph)
                and all(forced_degree[position] == 2 for position in component)
            ):
                return False

        return True

    def propagate(positions):
        pending = deque(positions)

        while pending:
            position = pending.popleft()

            for port, edge in graph[position].items():
                target = edge["target"]
                entry = edge["entry"]

                # Both endpoints must agree whether this edge is used.
                allowed = {
                    port in directions[trace]
                    for trace in domains[position]
                }
                previous = domains[target]
                narrowed = frozenset(
                    trace
                    for trace in previous
                    if (entry in directions[trace]) in allowed
                )

                if not narrowed:
                    return False

                if narrowed != previous:
                    trail.append((target, previous))
                    domains[target] = narrowed
                    pending.append(target)

        return connections_valid()

    def next_position():
        return min(
            (
                position
                for position in graph
                if len(domains[position]) > 1
            ),
            key=lambda position: len(domains[position]),
            default=None,
        )

    def filled_board():
        result = [line.copy() for line in board]
        for (row, column), candidates in domains.items():
            result[row][column] = next(iter(candidates))
        return result


    if not propagate(graph):
        return None

    # Initial deductions apply to every branch.
    trail.clear()

    position = next_position()
    if position is None:
        return filled_board()

    stack = [(position, iter(sorted(domains[position])), 0)]

    while stack:
        position, choices, checkpoint = stack[-1]

        while len(trail) > checkpoint:
            changed_position, previous = trail.pop()
            domains[changed_position] = previous

        trace = next(choices, None)
        if trace is None:
            stack.pop()
            continue

        trail.append((position, domains[position]))
        domains[position] = frozenset((trace,))

        if not propagate((position,)):
            continue

        position = next_position()
        if position is None:
            return filled_board()

        stack.append((
            position,
            iter(sorted(domains[position])),
            len(trail),
        ))

    return None


if __name__ == "__main__":
    aoc = AoC(day=9, title="Peaceful Parlor")
    damaged_mainboard = aoc.read_input(is_test=False, parse_line=list)

    # Part 1
    def solution_1():
        mainboard = fill_forced_traces(damaged_mainboard)
        printing_duration_ms = board_printing_duration(mainboard)

        return printing_duration_ms

    # Part 2
    def solution_2():
        mainboard = fill_forced_traces(damaged_mainboard)
        mainboard = find_single_circuit(mainboard)
        if mainboard is None:
            raise ValueError("No complete find_single_circuit exists")

        printing_duration_ms = board_printing_duration(mainboard)

        return printing_duration_ms


    aoc.run([solution_1, solution_2])
