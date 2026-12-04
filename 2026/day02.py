from aoc import AoC

WAYPOINT_PATTERN = "roygbv"
INITIAL_WAYPOINT = "r"


def build_distance_table(pattern):
    distance_table = []
    waypoint_indices = {waypoint: i for i, waypoint in enumerate(pattern)}

    for i in range(len(pattern)):
        row = []
        for j in range(len(pattern)):
            distance = j - i
            row.append(distance if distance > 0 else len(pattern) + distance)
        distance_table.append(row)

    return distance_table, waypoint_indices


def calculate_total_distance(program, distance_table, waypoint_indices):
    waypoints = list(program)
    total_distance = 0

    for i in range(len(waypoints)):
        current_waypoint = waypoint_indices[waypoints[i]]
        previous_waypoint = waypoint_indices[
            waypoints[i - 1] if i > 0 else INITIAL_WAYPOINT
        ]

        distance = distance_table[previous_waypoint][current_waypoint]
        total_distance += distance

    return total_distance


def maximize_distance(program, distance_table, waypoint_indices):
    waypoints = list(program)
    waypoint_counts = {
        waypoint: waypoints.count(waypoint) for waypoint in set(waypoints)
    }

    ordered_waypoints = []
    remaining_waypoints = list(waypoint_counts.keys())
    distances_from_current = distance_table[waypoint_indices[INITIAL_WAYPOINT]]

    while remaining_waypoints:
        distances = [
            distances_from_current[waypoint_indices[waypoint]]
            for waypoint in remaining_waypoints
        ]
        farthest_index = distances.index(max(distances))
        waypoint = remaining_waypoints[farthest_index]
        ordered_waypoints.append(waypoint)
        remaining_waypoints.remove(waypoint)
        distances_from_current = distance_table[waypoint_indices[waypoint]]

    rearranged_program = "".join(
        [waypoint * waypoint_counts[waypoint] for waypoint in ordered_waypoints]
    )
    return rearranged_program


if __name__ == "__main__":
    aoc = AoC(day=2, title="Fulminating Farmland")
    program = aoc.read_input(is_test=False)[0]

    # Part 1
    def solution_1():
        distance_table, waypoint_indices = build_distance_table(WAYPOINT_PATTERN)
        return calculate_total_distance(program, distance_table, waypoint_indices)

    # Part 2
    def solution_2():
        distance_table, waypoint_indices = build_distance_table(WAYPOINT_PATTERN)
        rearranged_program = maximize_distance(
            program, distance_table, waypoint_indices
        )
        return calculate_total_distance(
            rearranged_program, distance_table, waypoint_indices
        )

    aoc.run([solution_1, solution_2])
