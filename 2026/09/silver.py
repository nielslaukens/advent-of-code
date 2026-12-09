from tools import tuple_tools

with open("input.txt", "r") as f:
    pcb = [
        list(line.strip())
        for line in f.readlines()
    ]
pcb_size = (len(pcb), len(pcb[0]))

def neighbors(pcb: list[list[str]], pos: tuple[int, int]) -> dict:
    neig = {}
    neig_coords = {
        'left': (pos[0], pos[1]-1),
        'right': (pos[0], pos[1]+1),
        'up': (pos[0]-1, pos[1]),
        'down': (pos[0]+1, pos[1]),
    }
    for name, coord in neig_coords.items():
        if tuple_tools.index_in_range(coord, pcb_size):
            n = tuple_tools.nested_array_func(pcb)(coord)
            neig[name] = n
        else:
            neig[name] = None
    return neig

def neighbor_connect(n: dict[str, str | None]) -> dict[str, bool|None]:
    for k, v in n.items():
        if v is None or v == '#':
            n[k] = False
        elif v == '.':
            n[k] = None
        elif v == '-':
            if k == 'left' or k == 'right':
                n[k] = True
            elif k == 'up' or k == 'down':
                n[k] = False
            else:
                raise RuntimeError("unreachable")
        elif v == '|':
            if k == 'left' or k == 'right':
                n[k] = False
            elif k == 'up' or k == 'down':
                n[k] = True
            else:
                raise RuntimeError("unreachable")
        elif v == 'F':
            if k == 'up' or k == 'left':
                n[k] = True
            elif k == 'down' or k == 'right':
                n[k] = False
            else:
                raise RuntimeError("unreachable")
        elif v == '7':
            if k == 'right' or k == 'up':
                n[k] = True
            elif k == 'left' or k == 'down':
                n[k] = False
            else:
                raise RuntimeError("unreachable")
        elif v == 'J':
            if k == 'down' or k == 'right':
                n[k] = True
            elif k == 'up' or k == 'left':
                n[k] = False
            else:
                raise RuntimeError("unreachable")
        elif v == 'L':
            if k == 'left' or k == 'down':
                n[k] = True
            elif k == 'right' or k == 'up':
                n[k] = False
            else:
                raise RuntimeError("unreachable")
        else:
            raise RuntimeError("unreachable")
    return n

def connect_two(connectable: dict[str, bool | None], c: tuple[int, int]):
    assert sum([
        1 if v else 0
        for k, v in connectable.items()
    ]) == 2

    global pcb
    if connectable['left'] and connectable['right']:
        pcb[c[0]][c[1]] = '-'
    elif connectable['up'] and connectable['down']:
        pcb[c[0]][c[1]] = '|'
    elif connectable['down'] and connectable['right']:
        pcb[c[0]][c[1]] = 'F'
    elif connectable['left'] and connectable['down']:
        pcb[c[0]][c[1]] = '7'
    elif connectable['up'] and connectable['right']:
        pcb[c[0]][c[1]] = 'L'
    elif connectable['left'] and connectable['up']:
        pcb[c[0]][c[1]] = 'J'
    else:
        raise RuntimeError("unreachable")

def try_fill_in() -> bool:
    global pcb
    changed = False
    for i in range(pcb_size[0]):
        for j in range(pcb_size[1]):
            c = (i, j)
            trace = pcb[c[0]][c[1]]
            if trace != '.':
                continue

            n = neighbors(pcb, c)
            connectable = neighbor_connect(n)
            n_connectable = sum([
                1 if _ is None or _ is True else 0
                for _ in connectable.values()
            ])
            n_must_connect = sum([
                1 if _ is True else 0
                for _ in connectable.values()
            ])

            if n_connectable == 2:
                connectable = {
                    k: True if v is None or v is True else False
                    for k, v in connectable.items()
                }
                connect_two(connectable, c)
                changed = True
            if n_must_connect == 2:
                connect_two(connectable, c)
                changed = True

    return changed

def print_pcb(pcb: list[list[str]]) -> None:
    for row in pcb:
        print(''.join(row))

print_pcb(pcb)

changed = True
while changed:
    changed = try_fill_in()
    #print()
    #print_pcb(pcb)

print()
def price(pcb: list[list[str]]) -> int:
    COST = {
        '#': 0,
        '.': 0,
        '|': 2,
        '-': 3,
        'F': 5,
        '7': 7,
        'L': 11,
        'J': 13,
    }
    total_cost = 0
    for i, row in enumerate(pcb):
        for j, cell in enumerate(row):
            base_cost = COST[cell]
            position_factor = 1 + i + 1000*j
            total_cost += base_cost * position_factor
    return total_cost

print(price(pcb))
