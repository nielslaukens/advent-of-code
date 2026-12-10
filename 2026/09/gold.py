import itertools

import numpy as np

from tools import numpy_tools, tree, tuple_tools


TILE_FROM_DIR: dict[frozenset, str] = {
    frozenset(['left', 'right']): '-',
    frozenset(['up', 'down']): '|',
    frozenset(['up', 'right']): 'L',
    frozenset(['right', 'down']): 'F',
    frozenset(['down', 'left']): '7',
    frozenset(['left', 'up']): 'J',
}
def neighbours(shape: tuple[int, int], c: tuple[int, int]) -> dict[str, tuple[int, int]]:
    n = {
        'up': (c[0]-1, c[1]),
        'down': (c[0]+1, c[1]),
        'left': (c[0], c[1]-1),
        'right': (c[0], c[1]+1),
    }
    n = {
        k: v
        for k, v in n.items()
        if tuple_tools.index_in_range(v, shape)
    }
    return n

def next_tile_coord(tile: str, coords: tuple[int, int], prev_coords: tuple[int, int] | None = None, pick=0) -> tuple[int, int]:
    if tile in '#.':
        raise ValueError("not a trace")

    if tile == '-':
        ways = [
            (coords[0], coords[1] - 1),
            (coords[0], coords[1] + 1),
        ]
    elif tile == '|':
        ways = [
            (coords[0] - 1, coords[1]),
            (coords[0] + 1, coords[1]),
        ]
    elif tile == 'L':
        ways = [
            (coords[0] - 1, coords[1]),
            (coords[0], coords[1] + 1),
        ]
    elif tile == 'F':
        ways = [
            (coords[0], coords[1] + 1),
            (coords[0] + 1, coords[1]),
        ]
    elif tile == '7':
        ways = [
            (coords[0] + 1, coords[1]),
            (coords[0], coords[1] - 1),
        ]
    elif tile == 'J':
        ways = [
            (coords[0], coords[1] - 1),
            (coords[0] - 1, coords[1]),
        ]
    else:
        raise AssertionError('unknown tile')

    if prev_coords is None:
        return ways[pick]  # arbitrarily pick
    if prev_coords == ways[0]:
        return ways[1]
    if prev_coords == ways[1]:
        return ways[0]
    raise ValueError('tile unreachable from prev_coords')

def trace(pcb: np.ndarray, coords: tuple[int, int]) -> list[tuple[int, int]]:
    """
    Return coordinates of a trace
    if ret[0] == ret[-1], the trace forms a cycle
    """
    assert pcb[coords] not in '#.'

    c = [coords]

    p = coords
    q = None
    while True:
        p, q = next_tile_coord(pcb[p], p, q, 0), p
        if pcb[p] in '|-LF7J':
            c.append(p)
        else:
            break
        if p == coords: # cycle
            return c

    p = coords
    q = None
    while True:
        p, q = next_tile_coord(pcb[p], p, q, 1), p
        assert p != coords, 'cycle, but should have been detected in forward walk'
        if pcb[p] in '|-LF7J':
            c.insert(0, p)
        else:
            break

    return c


def tiles_from_coords(delta: tuple[int, int]) -> list[str]:
    if delta == (0, 1):  # moved right
        return list('J-7')
    elif delta == (0, -1):  # moved left
        return list('F-L')
    elif delta == (1, 0):  # moved down
        return list('L|J')
    elif delta == (-1, 0):  # moved up
        return list('7|F')
    raise AssertionError('unreachable')

def has_empty_tiles(pcb: np.ndarray) -> bool:
    s = 0
    with np.nditer(pcb) as it:
        for tile in it:
            if tile == '.':
                return True
    return False

def num_empty_tiles(pcb: np.ndarray) -> int:
    s = 0
    with np.nditer(pcb) as it:
        for tile in it:
            if tile == '.':
                s += 1
    return s

def price(pcb: np.ndarray) -> int:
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
    with np.nditer(pcb, flags=['multi_index'], op_flags=['readonly']) as it:
        for tile in it:
            base_cost = COST[tile.item()]
            position_factor = 1 + it.multi_index[0] + 1000*it.multi_index[1]
            total_cost += base_cost * position_factor
    return total_cost

def tile_directions(tile: str) -> set[tuple[int, int]] | None:
    if tile == '-':
        return set([(0, -1), (0, 1)])
    elif tile == '|':
        return set([(-1, 0), (1, 0)])
    elif tile == 'L':
        return set([(-1, 0), (0, 1)])
    elif tile == 'F':
        return set([(0, 1), (1, 0)])
    elif tile == '7':
        return set([(1, 0), (0, -1)])
    elif tile == 'J':
        return set([(0, -1), (-1, 0)])
    elif tile == '#':
        return set()
    else:
        return None

def is_compatible(tile: str, neighbor: str, delta: tuple[int, int]) -> bool:
    if neighbor == '.':
        return True

    overlap = {
        (0, 0): 1,
        delta: 1,
    }

    tile_dir = tile_directions(tile)
    assert tile_dir is not None
    for d in tile_dir:
        overlap[d] = overlap.get(d, 0) + 1

    neigh_dir = tile_directions(neighbor)
    assert neigh_dir is not None
    for d in neigh_dir:
        e = tuple_tools.tuple_add(d, delta)
        overlap[e] = overlap.get(e, 0) + 1

    compatible = overlap[(0, 0)] == overlap[delta]
    return compatible

def compatible_tiles(pcb: np.ndarray, coord: tuple[int, int]) -> set[str]:
    """
    Return all tiles that are valid at coord, based on direct neighbours
    """
    n = neighbours(pcb.shape, coord)
    n = {
        k: pcb[v]
        for k, v in n.items()
    }
    must = {
        'left': n.get('left', 'x') in "L-F",
        'right': n.get('right', 'x') in "J-7",
        'up': n.get('up', 'x') in "7|F",
        'down': n.get('down', 'x') in "J|L",
    }
    n_must = sum(must.values())

    if len(n) == 2:  # only 2 neighbouring cells
        return {TILE_FROM_DIR[frozenset(n.keys())]}
    elif n_must == 2:
        # 2 neigbours with (relevant) trace, must connect
        return {TILE_FROM_DIR[frozenset([
            k
            for k in must.keys()
            if must[k]
        ])]}
    if n_must > 2:
        raise ValueError("Invalid PCB")

    cant = {
        'left': n.get('left', 'x') in "|7J",
        'right': n.get('right', 'x') in "|FL",
        'up': n.get('up', 'x') in "-JL",
        'down': n.get('down', 'x') in "-F7",
    }
    possible = {
        k
        for k in n.keys()
        if not cant[k] and not must[k]
    }

    options = set()
    for dirs_ in itertools.combinations(possible, 2 - n_must):
        dirs = frozenset({k for k in must if must[k]} | set(dirs_))
        options.add(TILE_FROM_DIR[dirs])
    return options

def compatible_tiles_checked(pcb: np.ndarray, coord: tuple[int, int]) -> set[str]:
    options = compatible_tiles(pcb, coord)
    valid_options = set()
    for o in options:
        new_pcb = pcb.copy()
        new_pcb[coord] = o
        try:
            fill_in_certainties(new_pcb)
            t = trace(new_pcb, coord)
            if t[0] == t[-1] and len(t) < full_cycle_length:
                raise ValueError("cycle, but not full-length")

            valid_options.add(o)
        except ValueError:
            pass
    return valid_options

def fill_in_certainties(pcb: np.ndarray) -> int:
    filled = 0
    with np.nditer(pcb, flags=['multi_index']) as it:
        for tile in it:
            if tile != ".":
                continue

            c = compatible_tiles(pcb, it.multi_index)
            if len(c) == 1:
                pcb[it.multi_index] = next(iter(c))
                filled += 1

    return filled

def is_full_length_cycle(pcb: np.ndarray, coords: tuple[int, int]) -> bool|None:
    """
    Returns True if a full length cycle passes through coords
    Returns False if a non-full-length cycle passes through coords
    Returns None if coords is not part of a cycle
    """
    assert pcb[coords] not in '#.'

    cycle_len = 1

    p = coords
    q = None
    while True:
        p, q = next_tile_coord(pcb[p], p, q, 0), p
        if p == coords: # cycle
            return cycle_len == full_cycle_length
        if pcb[p] not in '|-LF7J':
            break
        cycle_len += 1

    return None


with open("input.txt", "r") as f:
    pcb = [
        [
            tile
            for tile in line.strip()
        ]
        for line in f.readlines()
    ]
    pcb = np.array(pcb, dtype=str)

print(numpy_tools.str_values_only(pcb))
full_cycle_length = 0
with np.nditer(pcb, op_flags=['readonly']) as it:
    for tile in it:
        if tile.item() in "-|FLJ7.":
            full_cycle_length += 1
print(f"{num_empty_tiles(pcb)} empty tiles; {full_cycle_length} full length")
while True:
    f = fill_in_certainties(pcb)
    if f == 0:
        break
print(f"{num_empty_tiles(pcb)} empty after naive filling")

checked = np.zeros(pcb.shape)
with np.nditer(pcb, flags=['multi_index']) as it:
    for tile in it:
        if checked[it.multi_index]:
            continue

        if tile.item() not in "-|LF7J":
            # not a trace
            continue

        print(f"{it.multi_index} ; {num_empty_tiles(pcb)}")

        t = trace(pcb, it.multi_index)
        assert len(t) == 1 or t[0] != t[-1], 'cycle not expected'
        for c in t:
            checked[c] = 1

        p = t[0]
        q = t[1] if len(t) > 1 else None
        while True:
            p, q = next_tile_coord(pcb[p].item(), p, q, 0), p
            options = compatible_tiles_checked(pcb, p)
            if len(options) == 1:
                pcb[p] = next(iter(options))
                checked[p] = 1
            else:
                break

        p = t[-1]
        q = t[-2] if len(t) > 2 else None
        while True:
            p, q = next_tile_coord(pcb[p].item(), p, q, 1), p
            options = compatible_tiles_checked(pcb, p)
            if len(options) == 1:
                pcb[p] = next(iter(options))
                checked[p] = 1
            else:
                break
print(f"{num_empty_tiles(pcb)} after aggressive filling")

# find an existing trace
with np.nditer(pcb, flags=['multi_index'], op_flags=['readonly']) as it:
    for tile in it:
        if tile.item() in "-|LF7J":
            p = it.multi_index
            break
assert p is not None

def branches(node) -> list[np.ndarray]:
    pcb, p, q, start_node = node
    try:
        p, q = next_tile_coord(pcb[p], p, q), p
    except ValueError:
        # tile p unreachable from q
        return []

    if not tuple_tools.index_in_range(p, pcb.shape):
        # ran into edge
        return []

    if pcb[p] == '#':
        # we ran into an obstacle, abort exploring this branch
        return []
    if pcb[p] != '.':
        # existing trace
        if p == start_node:  # cycle
            return []
        return [(pcb, p, q, start_node)]

    assert pcb[p] == '.'
    neighs = neighbours(pcb.shape, p)

    out = []
    for t in tiles_from_coords(tuple_tools.tuple_sub(p, q)):
        compatible_with_neighbours = True
        for n in neighs.values():
            if n != q and not is_compatible(t, pcb[n], tuple_tools.tuple_sub(n, p)):
                compatible_with_neighbours = False
                break
        if not compatible_with_neighbours:
            continue

        n = next_tile_coord(t, p, q)
        if not tuple_tools.index_in_range(n, pcb.shape):
            # we bumped into a wall
            continue

        new_pcb = pcb.copy()
        new_pcb[p] = t

        try:
            fill_in_certainties(new_pcb)
        except ValueError:
            continue
        if is_full_length_cycle(new_pcb, p) is False:
            # Non-full-length cycle found, abort this branch
            continue

        out.append((new_pcb, p, q, start_node))
    return out

it = tree.TraverseTreeDepthFirstPre((pcb, p, None, p), branches)
for node in it:
    #print(numpy_tools.str_values_only(node[0], node[1]))
    #print()
    n = next_tile_coord(node[0][node[1]], node[1], node[2])
    if n == p and not has_empty_tiles(node[0]):
        solution = node
        break

print()
print(numpy_tools.str_values_only(solution[0]))
print(price(solution[0]))
