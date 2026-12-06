from calendar import c
from collections import deque
from operator import mod

from aoc import AoC

TEST_COORDINATES = {"1": (11, 20), "2": (10, 22), "3": (12, 20)}
TEST_TARGET_NODE = "7"

COORDINATES = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
TARGET_NODE = "2026"


def find_all_connections(instructions):
    connections = {}

    for instruction in instructions:
        source, target = instruction.split("-")
        target = target.split(",")

        if source not in connections:
            connections[source] = target
        else:
            connections[source].extend(target)

        for t in target:
            if t not in connections:
                connections[t] = [source]
            else:
                connections[t].append(source)

    return connections


def find_rings(connections):
    if len(connections) == 0:
        return []

    if len(connections) == 1:
        return [set(connections)]

    removed_nodes = set()

    for node, targets in connections.copy().items():
        if len(targets) < 4:
            removed_nodes.add(node)
            connections.pop(node)

    for node, targets in connections.copy().items():
        for n in removed_nodes:
            if n in targets:
                connections[node].remove(n)

    return [removed_nodes, *find_rings(connections)]


def possible_deltas(steps):
    if steps == 0:
        return [(0, 0)]

    possible_deltas = []
    for i in range(-steps, steps + 1):
        missing_step = steps - abs(i)
        possible_deltas.extend([(i, missing_step), (i, -missing_step)])

    return possible_deltas


def shortest_path(connections, start, end):
    queue = deque([start])
    previous = {start: None}

    while queue:
        node = queue.popleft()
        if node == end:
            path = []
            while node is not None:
                path.append(node)
                node = previous[node]
            return path[::-1]

        for target in connections[node]:
            if target not in previous:
                previous[target] = node
                queue.append(target)

    return None


def find_coordinate(connections, coordinates, target_node):
    possible_deltas_cache = {}
    for node in coordinates:
        shortest_path_result = shortest_path(connections, node, target_node)
        deltas = (
            possible_deltas(len(shortest_path_result) - 1)
            if shortest_path_result
            else []
        )
        possible_deltas_cache[node] = deltas

    coord_candidates = None
    for node, distances in possible_deltas_cache.items():
        init_coord = coordinates[node]

        new_coords = {(init_coord[0] + dx, init_coord[1] + dy) for dx, dy in distances}

        if coord_candidates is None:
            coord_candidates = new_coords
        else:
            coord_candidates &= new_coords

    if coord_candidates is None:
        return []

    return sorted(coord_candidates)


def find_middle_coordinate(connections, coordinates, rings):
    middle_node, = rings[-1]
    radius = len(rings) - 1
    node_rings = {node: i for i, ring in enumerate(rings) for node in ring}
    candidates = [
        middle
        for middle in find_coordinate(connections, coordinates, middle_node)
        if all(
            radius - max(abs(coord[0] - middle[0]), abs(coord[1] - middle[1]))
            == node_rings[node]
            for node, coord in coordinates.items()
        )
    ]
    if len(candidates) != 1:
        raise ValueError(f"Expected one middle coordinate, found {len(candidates)} candidates")
    return candidates[0]


def find_node_coordinate(connections, coordinates, rings, target_node):
    middle_node, = rings[-1]
    middle_coord = coordinates[middle_node]
    radius = len(rings) - 1
    target_ring = next(i for i, ring in enumerate(rings) if target_node in ring)
    candidates = [
        candidate
        for candidate in find_coordinate(connections, coordinates, target_node)
        if radius
        - max(abs(candidate[0] - middle_coord[0]), abs(candidate[1] - middle_coord[1]))
        == target_ring
    ]
    if len(candidates) != 1:
        raise ValueError(f"Expected one node coordinate, found {len(candidates)} candidates")
    return candidates[0]


if __name__ == "__main__":
    aoc = AoC(day=6, title="Obscured Airfield")
    instruction_manual = aoc.read_input(is_test=False)
    target_node = TARGET_NODE
    known_coordinates = COORDINATES

    # Part 1
    def solution_1():
        all_connections = find_all_connections(instruction_manual)
        rings = find_rings(all_connections)
        middle_node, = rings[-1]
        return middle_node

    # Part 2
    def solution_2():
        all_connections = find_all_connections(instruction_manual)
        rings = find_rings(
            {node: targets[:] for node, targets in all_connections.items()}
        )
        middle_node, = rings[-1]
        middle_coord = find_middle_coordinate(
            all_connections, known_coordinates, rings
        )
        reference_coordinates = {**known_coordinates, middle_node: middle_coord}
        coord = find_node_coordinate(
            all_connections, reference_coordinates, rings, target_node
        )
        return f"{coord[0]},{coord[1]}"

    aoc.run([solution_1, solution_2])
