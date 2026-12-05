from aoc import AoC


def apply_bksp(state):
    if not state:
        return "0"

    if len(state) <= 1:
        return "0"

    return state[:-1]


def apply_oct(state):
    if not state:
        return "0"

    return format(int(state), "o")


def apply_replace(state, a, b):
    if not state:
        return "0"

    return state.replace(a, b)


def apply_div(state, a, b):
    if not state:
        return "0"

    return str(int(state) // int(b))


def apply_mult(state, a, b):
    if not state:
        return "0"

    return str(int(state) * int(b))


def apply_append(state, a):
    if not state:
        return "0"

    if state == "0":
        return a

    return state + a


def apply_button(state, button, max_length=None):
    if not state:
        return "0"

    button = button.strip("[]")

    new_state = ""

    if button == "bksp":
        new_state = apply_bksp(state)
    elif button == "oct":
        new_state = apply_oct(state)
    elif "->" in button:
        a, b = button.split("->")
        new_state = apply_replace(state, a, b)
    elif "/" in button:
        a, b = button.split("/")
        new_state = apply_div(state, a, b)
    elif "*" in button:
        a, b = button.split("*")
        new_state = apply_mult(state, a, b)
    else:
        new_state = apply_append(state, button)

    if max_length is None or len(new_state) <= max_length:
        return new_state
    else:
        return state


def press_buttons(initial_state, buttons, max_presses=None):
    states = [[initial_state]]

    counter = 0
    while True:
        new_states = []
        for state in states[-1]:
            for button in buttons:
                new_states.append(apply_button(state, button, max_length=4))
        states.append(list(set(new_states)))

        counter += 1
        if counter and counter == max_presses:
            break

        if sorted(states[-1]) == sorted(states[-2]):
            break

    return states


if __name__ == "__main__":
    aoc = AoC(day=5, title="Rhythmic Factory")
    (buttons,) = aoc.read_input(is_test=False, parse_line=lambda s: s.split())

    # Part 1: sum of total numbers reachable with 3 button presses
    def solution_1():
        states = press_buttons("0", buttons, 3)
        unique_states = {int(state) for sublist in states for state in sublist}
        return sum(unique_states)

    # Part 2: sum of total numbers reachable with unlimited button presses,
    # limited to 4-digit output
    def solution_2():
        states = press_buttons("0", buttons)
        unique_states = {int(state) for sublist in states for state in sublist}
        return sum(unique_states)

    aoc.run([solution_1, solution_2])
