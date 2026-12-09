import copy
import enum
import functools
import itertools
import typing
from typing import Any

import numpy as np

from tools import tree

class Direction(enum.Enum):
    UP = 1
    DOWN = 2
    LEFT = 3
    RIGHT = 4

class Tile:
    def __init__(self, s: str):
        self.s = s

    def __str__(self) -> str:
        return self.s

    def __repr__(self) -> str:
        return f"Tile({self.s})"

    def can_connect(self, direction: Direction) -> bool|None:
        if self.s == '#':
            return False
        if self.s == '.':
            return None
        if direction == Direction.UP:
            return self.s in ['|', 'L', 'J']
        if direction == Direction.DOWN:
            return self.s in ['|', 'F', '7']
        if direction == Direction.LEFT:
            return self.s in ['-', '7', 'J']
        if direction == Direction.RIGHT:
            return self.s in ['-', 'F', 'L']
        raise RuntimeError('unreachable')

    @classmethod
    def from_directions(cls, directions: set[Direction]) -> 'Tile':
        if len(directions) != 2:
            raise ValueError("Must have 2 directions")

        if Direction.UP in directions and Direction.DOWN in directions:
            return cls('|')
        if Direction.LEFT in directions and Direction.RIGHT in directions:
            return cls('-')
        if Direction.UP in directions and Direction.RIGHT in directions:
            return cls('L')
        if Direction.RIGHT in directions and Direction.DOWN in directions:
            return cls('F')
        if Direction.DOWN in directions and Direction.LEFT in directions:
            return cls('7')
        if Direction.LEFT in directions and Direction.UP in directions:
            return cls('J')
        raise RuntimeError('unreachable')

    @classmethod
    def from_neighbors(cls, neighbors: dict[Direction, Tile|None]) -> list['Tile']:
        can_connect = {
            Direction.UP: neighbors[Direction.UP].can_connect(direction=Direction.DOWN) if neighbors.get(Direction.UP) is not None else False,
            Direction.LEFT: neighbors[Direction.LEFT].can_connect(direction=Direction.RIGHT) if neighbors.get(Direction.LEFT) is not None else False,
            Direction.RIGHT: neighbors[Direction.RIGHT].can_connect(direction=Direction.LEFT) if neighbors.get(Direction.RIGHT) is not None else False,
            Direction.DOWN: neighbors[Direction.DOWN].can_connect(direction=Direction.UP) if neighbors.get(Direction.DOWN) is not None else False,
        }
        must_connect = {
            k
            for k, v in can_connect.items()
            if v is True
        }
        allow_connect = {
            k
            for k, v in can_connect.items()
            if v is True or v is None
        }

        assert len(must_connect) <= 2, 'logic error'
        assert len(allow_connect) >= 2, 'logic error'

        options = []
        for other_tuple in itertools.combinations([
            k
            for k in can_connect.keys()
            if can_connect[k] is not False and k not in must_connect
        ], 2 - len(must_connect)):
            dirs = must_connect | set(other_tuple)
            options.append(cls.from_directions(dirs))
        return options

class Pcb:
    def __init__(self, pcb: list[list[Tile]]) -> None:
        self.pcb = pcb

    @functools.cached_property
    def size(self) -> tuple[int, int]:
        return (len(self.pcb), len(self.pcb[0]))

    def __str__(self) -> str:
        return '\n'+'\n'.join([
            ''.join([str(tile) for tile in row])
            for row in self.pcb
        ])

    def unknowns(self) -> int:
        return sum([
            1 if cell.s == '.' else 0
            for i, row in enumerate(self.pcb)
            for j, cell in enumerate(row)
        ])

    def price(self) -> int:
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
        for i, row in enumerate(self.pcb):
            for j, cell in enumerate(row):
                base_cost = COST[cell.s]
                position_factor = 1 + i + 1000*j
                total_cost += base_cost * position_factor
        return total_cost

    def iter(self, callback: typing.Callable[[Tile, tuple[int, int], dict[Direction, Tile|None]], int]) -> int:
        res = 0
        for i, row in enumerate(self.pcb):
            for j, tile in enumerate(row):
                n = self._neighbours(i, j)
                res += callback(tile, (i, j), n)
        return res

    def _neighbours(self, i: int, j: int) -> dict[Any, Any]:
        n = {}
        if 0 <= i - 1:
            n[Direction.UP] = self.pcb[i - 1][j]
        if 0 <= j - 1:
            n[Direction.LEFT] = self.pcb[i][j - 1]
        if i + 1 <= self.size[0] - 1:
            n[Direction.DOWN] = self.pcb[i + 1][j]
        if j + 1 <= self.size[1] - 1:
            n[Direction.RIGHT] = self.pcb[i][j + 1]
        return n

    def fill_in_certainties(self) -> Pcb:
        new_pcb = Pcb(copy.deepcopy(self.pcb))
        def try_fill_in(tile, coord, neigh) -> int:
            if tile.s != '.':
                return 0
            t = Tile.from_neighbors(neigh)
            if len(t) > 1:
                return 0
            new_pcb.pcb[coord[0]][coord[1]] = t[0]
            return 1

        changed = 1
        while changed:
            changed = new_pcb.iter(try_fill_in)
        return new_pcb

    def try_uncertainties(self) -> list[Pcb]:
        for i, row in enumerate(self.pcb):
            for j, tile in enumerate(row):
                if tile.s == '.':
                    options = Tile.from_neighbors(self._neighbours(i, j))
                    assert len(options) > 1, 'should already be filled in as a certainty'
                    pcbs = []
                    for opt in options:
                        new_pcb = Pcb(copy.deepcopy(self.pcb))
                        new_pcb.pcb[i][j] = opt
                        pcbs.append(new_pcb)
                    return pcbs
        return []

    def _walk(self, current_coords: tuple[int, int], prev_coords: tuple[int, int] | None, pick: int = 0) -> tuple[int, int]:
        tile = self.pcb[current_coords[0]][current_coords[1]]
        if tile.s in ['#', '.']:
             raise ValueError("not a trace")
        if tile.s == '-':
            neig = [
                (current_coords[0], current_coords[1]-1),
                (current_coords[0], current_coords[1]+1),
            ]
        elif tile.s == '|':
            neig = [
                (current_coords[0]-1, current_coords[1]),
                (current_coords[0]+1, current_coords[1]),
            ]
        elif tile.s == 'L':
            neig = [
                (current_coords[0]-1, current_coords[1]),
                (current_coords[0], current_coords[1]+1),
            ]
        elif tile.s == 'F':
            neig = [
                (current_coords[0], current_coords[1]+1),
                (current_coords[0]+1, current_coords[1]),
            ]
        elif tile.s == '7':
            neig = [
                (current_coords[0]+1, current_coords[1]),
                (current_coords[0], current_coords[1]-1),
            ]
        elif tile.s == 'J':
            neig = [
                (current_coords[0], current_coords[1]-1),
                (current_coords[0]-1, current_coords[1]),
            ]
        else:
            raise AssertionError('unreachable')

        if prev_coords is None:
            return neig[pick]
        if prev_coords == neig[0]:
            return neig[1]
        if prev_coords == neig[1]:
            return neig[0]
        raise AssertionError('unreachable')

    def walk_cycle(self, coords: tuple[int, int]) -> list[tuple[int, int]]:
        c = [
            coords,
        ]
        p = coords
        n = self._walk(coords, None)
        while n != coords:
            if self.pcb[n[0]][n[1]] == '.':
                return ValueError('not a cycle')
            c.append(n)
            n, p = self._walk(n, p), n

        return c

    def num_of_cycles(self) -> int:
        cycle_id = np.full(self.size, fill_value=-1, dtype=int)
        max_cycle = 0
        for i, row in enumerate(self.pcb):
            for j, tile in enumerate(row):
                if self.pcb[i][j].s in ['#', '.']:
                    cycle_id[i, j] = 0
                if cycle_id[i, j] >= 0:
                    continue
                try:
                    cycle = self.walk_cycle((i, j))
                    for c in cycle:
                        cycle_id[c] = max_cycle+1
                    max_cycle += 1
                except ValueError:
                    pass
        return max_cycle


with open("input.txt", "r") as f:
    pcb = Pcb([
        [
            Tile(tile)
            for tile in line.strip()
        ]
        for line in f.readlines()
    ])
#print(pcb)
#print()
pcb = pcb.fill_in_certainties()

def branches(pcb: Pcb) -> typing.Generator[Pcb, None, None]:
    for opt in pcb.try_uncertainties():
        try:
            new_pcb = opt.fill_in_certainties()
            yield new_pcb
        except AssertionError as e:
            pass  # impossible PCB; probably because of a bad choice earlier

solution = None
it = tree.TraverseTreeDepthFirstPre(pcb, branches)
for node in it:
    #print(node)
    nc = node.num_of_cycles()
    if nc > 1:
        #print('multiple cycles found, dropping this branch')
        it.dont_descend_into_current_node()
        continue
    u = node.unknowns()
    print(f"Unknowns: {u}")
    if nc == 1 and u > 0:
        #print('one cycle, with still tiles to go; dropping this branch')
        it.dont_descend_into_current_node()
        continue
    if node.unknowns() == 0:
        solution = node
        break

print(solution)
print(solution.price())
