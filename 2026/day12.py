from aoc import AoC


def recursive_connections(diagram, distances):
    from heapq import heappop, heappush

    last = len(diagram) - 1
    mid = len(diagram) // 2

    doors = [
        ("l", (mid, 0, "l")),
        ("t", (0, mid, "t")),
        ("r", (mid, last, "r")),
        ("b", (last, mid, "b")),
    ]

    moves = {
        "l": (0, -1, "r"),
        "r": (0, 1, "l"),
        "t": (-1, 0, "b"),
        "b": (1, 0, "t"),
    }

    # The four-door summary is exact only if off-center doors are dead ends.
    left, *_, right = zip(*diagram)
    for side, edge in zip("ltrb", (left, diagram[0], right, diagram[-1])):
        for i, name in enumerate(edge):
            if i != mid and any(side in (a, b) for a, b, _ in distances[name]):
                raise ValueError(f"Usable off-center door on side {side} at index {i}")

    result = []

    for i, (side, start) in enumerate(doors[:-1]):
        queue = [(0, start)]
        visited = {}

        while queue:
            cost, node = heappop(queue)

            if node in visited:
                continue

            visited[node] = cost
            y, x, door = node

            # Move through the current room.
            for a, b, steps in distances[diagram[y][x]]:
                if door == a:
                    heappush(queue, (cost + steps, (y, x, b)))
                elif door == b:
                    heappush(queue, (cost + steps, (y, x, a)))

            # Cross into the adjacent room.
            dy, dx, opposite = moves[door]
            ny, nx = y + dy, x + dx

            if 0 <= ny <= last and 0 <= nx <= last:
                heappush(queue, (cost + 1, (ny, nx, opposite)))

        for other, end in doors[i + 1 :]:
            if end in visited:
                result.append((side, other, visited[end]))

    return result


def mundane_connections(diagram):
    from collections import deque

    last = len(diagram) - 1
    left, *_, right = zip(*diagram)
    doors = [
        ("l", (left.index("."), 0)),
        ("t", (0, diagram[0].index("."))),
        ("r", (right.index("."), last)),
        ("b", (last, diagram[last].index("."))),
    ]
    result = []
    for i, (side, start) in enumerate(doors[:-1]):
        distances = {start: 0}
        queue = deque([start])
        while queue:
            y, x = queue.popleft()
            for r, c in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if not (0 <= r <= last and 0 <= c <= last):
                    continue
                if diagram[r][c] == "." and (r, c) not in distances:
                    distances[r, c] = distances[y, x] + 1
                    queue.append((r, c))
        for other, end in doors[i + 1 :]:
            if end in distances:
                result.append((side, other, distances[end]))
    return result


def parse_schematic(schematic):
    room_indices = [i for i, line in enumerate(schematic) if line.startswith("Room")]

    rooms = {}

    for i, room_idx in enumerate(room_indices):
        next_room_idx = (
            room_indices[i + 1] - 2 if i < len(room_indices) - 1 else len(schematic)
        )
        room = schematic[room_idx:next_room_idx]

        name = room[0][6]

        r_str = "\n".join(room[2:])
        recursive, mundane = r_str.split("\n\n")

        rooms[name] = {
            "recursive": [list(l) for l in recursive.split("\n")],
            "mundane": [list(l) for l in mundane.split("\n")],
        }

    return rooms


if __name__ == "__main__":
    aoc = AoC(day=12, title="Unfathomable Workshop", is_test=False)
    rooms = parse_schematic(aoc.read_input())

    # Part 1
    def solution_1():
        distances = {
            name: mundane_connections(room["mundane"]) for name, room in rooms.items()
        }

        for _ in range(8):
            distances = {
                name: recursive_connections(room["recursive"], distances)
                for name, room in rooms.items()
            }

        workshop = recursive_connections(rooms["T"]["recursive"], distances)
        return next(steps for a, b, steps in workshop if (a, b) == ("l", "r"))

    aoc.run([solution_1])
