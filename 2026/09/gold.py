import numpy as np

from tools import numpy_tools, tree, tuple_tools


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

def next_tile_coord(tile: str, coords: tuple[int, int], prev_coords: tuple[int, int] | None = None) -> tuple[int, int]:
    if tile in ['#', '.']:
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
        return ways[0]  # arbitrarily pick 0
    if prev_coords == ways[0]:
        return ways[1]
    if prev_coords == ways[1]:
        return ways[0]
    raise ValueError('tile unreachable from prev_coords')

def tiles_from_coords(delta: tuple[int, int]) -> list[str]:
    if delta == (0, 1):  # moved right
        return ['J', '-', '7']
    elif delta == (0, -1):  # moved left
        return ['F', '-', 'L']
    elif delta == (1, 0):  # moved down
        return ['L', '|', 'J']
    elif delta == (-1, 0):  # moved up
        return ['7', '|', 'F']
    raise AssertionError('unreachable')

def empty_tiles(pcb: np.ndarray) -> int:
    s = 0
    with np.nditer(pcb) as it:
        for tile in it:
            if tile == '.':
                return True
    return False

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

# find an existing trace
with np.nditer(pcb, flags=['multi_index'], op_flags=['readonly']) as it:
    for tile in it:
        if tile in ["-", "|", "L", "F", "7", "J"]:
            p = it.multi_index
            break
assert p is not None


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

TILE_FROM_DIR: dict[frozenset, str] = {
    frozenset(['left', 'right']): '-',
    frozenset(['up', 'down']): '|',
    frozenset(['up', 'right']): 'L',
    frozenset(['right', 'down']): 'F',
    frozenset(['down', 'left']): '7',
    frozenset(['left', 'up']): 'J',
}
def fill_in_certainties(pcb: np.ndarray):
    with np.nditer(pcb, flags=['multi_index']) as it:
        for tile in it:
            if tile != ".":
                continue

            n = neighbours(pcb.shape, it.multi_index)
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
            if len(n) == 2:
                pcb[it.multi_index] = TILE_FROM_DIR[frozenset(n.keys())]
            elif n_must == 2:
                pcb[it.multi_index] = TILE_FROM_DIR[frozenset([
                    k
                    for k in must.keys()
                    if must[k]
                ])]
            else:
                # other opportunities?
                pass
    return pcb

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
        #fill_in_certainties(new_pcb)
        out.append((new_pcb, p, q, start_node))
    return out

it = tree.TraverseTreeDepthFirstPre((pcb, p, None, p), branches)
for node in it:
    #print(numpy_tools.str_values_only(node[0], node[1]))
    #print()
    n = next_tile_coord(node[0][node[1]], node[1], node[2])
    if n == p and not empty_tiles(node[0]):
        solution = node
        break

print(numpy_tools.str_values_only(solution[0]))
print(price(solution[0]))
