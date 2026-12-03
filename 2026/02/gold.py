import collections

ORDER = list("roygbv")
ORDER_INV = {
    c: i
    for i, c in enumerate(ORDER)
}

def run_program(prog: str) -> int:
    position = 0
    for instruction in prog:
        current_color = position % len(ORDER)
        steps = ORDER_INV[instruction] - current_color
        while steps <= 0:
            steps += len(ORDER)
        # print(f"current position: {position} ({ORDER[current_color]}) "
        #       f"instr {instruction} "
        #       f"steps {steps}")
        position += steps

    return position

def optimize_program(prog: str) -> int:
    FURTHEST_ORDER = list(reversed(ORDER))
    FURTHEST_ORDER.insert(0, FURTHEST_ORDER.pop())
    instructions = collections.Counter(prog)
    furthest_program = ''.join([
        color * instructions[color]
        for color in FURTHEST_ORDER
    ])
    return run_program(furthest_program)

with open("input.txt", "r") as f:
    programs = [_.strip() for _ in f.readlines()]

for program in programs:
    distance = optimize_program(program)
    print(distance, program)
