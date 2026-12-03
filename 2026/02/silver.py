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

with open("input.txt", "r") as f:
    programs = [_.strip() for _ in f.readlines()]

for program in programs:
    distance = run_program(program)
    print(distance, program)
