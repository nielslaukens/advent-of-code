import itertools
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
    full_columns = {_ for _ in range(len(region[0]))}
    for i, row in enumerate(region):
        for j, cell in enumerate(row):
            if cell != "#" and j in full_columns:
                full_columns.remove(j)

    total_steps = 0
    for i, j in itertools.pairwise(full_columns):
        steps = do_single_robot(region[:, i:(j + 1)])
        total_steps += steps

    return total_steps

def do_single_robot(region: np.ndarray) -> int:
    robot = []
    safe = []
    for i, row in enumerate(region):
        for j, cell in enumerate(row):
            if cell == "@":
                robot.append((i, j))
            elif cell == "S":
                safe.append((i, j))

    assert len(robot) == len(safe) == 1
    robot = robot[0]
    safe = safe[0]

    def edges(node) -> list[astar.CostNode]:
        neig = list(tuple_tools.adjacent_positions(node))
        neig = [
            astar.CostNode(1, _)
            for _ in neig
            if region[_] == '.' or region[_] == 'S'
        ]
        return neig
    def cost_est(n) -> int:
        return tuple_tools.manhattan_distance(n, safe)
    instructions = astar.find_best_path(robot, safe, edges, cost_est)

    steps = instructions[safe].cost
    print(f" subregion: {steps}")
    return steps

p = 1
for i, r in enumerate(regions):
    res = do_region(r)
    print(f"Region {i}: {res}")
    p *= res

print(f"Final product: {p}")
