from pprint import pprint

import numpy as np

from tools import tuple_tools
from tools.graph import astar

INPUT = "input.txt"

regions = []
with open(INPUT) as f:
    region = []
    for row in f.readlines():
        row = row.strip()
        if row == "":
            regions.append(np.array(region))
            region = []
        else:
            region.append(list(row))
    if len(region):
        regions.append(np.array(region))
#pprint(regions)

def do_region(region: np.ndarray) -> int:
    robots = []
    safe = []
    for i, row in enumerate(region):
        for j, cell in enumerate(row):
            if cell == '@':
                robots.append((i, j))
                region[i, j] = '.'  # turn into normal hallway
            if cell == 'S':
                safe.append((i, j))
                region[i, j] = '.'  # turn into normal hallway

    assert len(robots) == len(safe)
    assert 'robot[N] needs to go to safe[N], unchecked but true'

    def edges(robots: tuple) -> list[astar.CostNode]:
        o = []
        for d in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            o_ = []
            for r in robots:
                new_pos = tuple_tools.tuple_add(r, d)
                if region[new_pos] == '#':
                    o_.append(r)  # stay
                else:
                    o_.append(new_pos)
            o.append(tuple(o_))
        return [
            astar.CostNode(1, _)
            for _ in o
        ]
    def lower_bound(robots: tuple) -> int:
        d = max([
            tuple_tools.manhattan_distance(r, safe[i])
            for i, r in enumerate(robots)
        ])
        return d
    path = astar.find_best_path(tuple(robots), tuple(safe), edges, lower_bound)

    answer = path[tuple(safe)]
    return answer.cost


p = 1
for i, r in enumerate(regions):
    res = do_region(r)
    print(f"Region {i}: {res}")
    p *= res

print(f"Final product: {p}")
