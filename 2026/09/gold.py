import dataclasses
import enum
import functools
import itertools
import typing

import numpy as np

from tools import tuple_tools, tree

INPUT = "input.txt"

Coord = tuple[int, int]

class Direction(enum.Enum):
    UP = 'U'
    DOWN = 'D'
    LEFT = 'L'
    RIGHT = 'R'

    @property
    def opposite(self) -> Direction:
        _ = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
        }
        return _[self]

    def apply_to(self, coord: tuple[int, int]) -> tuple[int, int]:
        DELTA = {
            Direction.UP: (-1, 0),
            Direction.DOWN: (1, 0),
            Direction.LEFT: (0, -1),
            Direction.RIGHT: (0, 1),
        }
        return tuple_tools.tuple_add(coord, DELTA[self])


@dataclasses.dataclass(frozen=True)
class NeighbourTiles:
    up: Tile
    left: Tile
    right: Tile
    down: Tile

    def items(self) -> typing.Iterable[tuple[Direction, Tile]]:
        return [
            (Direction.UP, self.up),
            (Direction.LEFT, self.left),
            (Direction.RIGHT, self.right),
            (Direction.DOWN, self.down),
        ]

class Tile(enum.Enum):
    O = ('#', '#', 0, set())
    E = ('.', ' ', 0, None)
    UD = ('|', '│', 2, {Direction.UP, Direction.DOWN})
    LR = ('-', '─', 3, {Direction.LEFT, Direction.RIGHT})
    DR = ('F', '┌', 5, {Direction.DOWN, Direction.RIGHT})
    DL = ('7', '┐', 7, {Direction.DOWN, Direction.LEFT})
    UR = ('L', '└', 11, {Direction.UP, Direction.RIGHT})
    UL = ('J', '┘', 13, {Direction.UP, Direction.LEFT})

    def __new__(cls, ascii: str, unicode: str, cost: int, connects_to: set[Direction]|None) -> 'Tile':
        obj = object.__new__(cls)
        obj._value_ = ascii
        obj.unicode = unicode
        obj.cost = cost
        obj.connects_to = None if connects_to is None else frozenset(connects_to)
        return obj

    @classmethod
    def from_directions(cls, dirs: set[Direction]|None) -> 'Tile':
        if isinstance(dirs, set):
            dirs = frozenset(dirs)
        for t in Tile:
            if t.connects_to == dirs:
                return t
        raise ValueError(f"No tile connects to {dirs}")

    @classmethod
    @functools.lru_cache()
    def from_neighbours(cls, n: NeighbourTiles) -> set[Tile]:
        """
        Return possible tiles that are compatible with all neighbours.
        """
        can: set[Direction] = {_ for _ in Direction}
        must: set[Direction] = set()
        for d, t in n.items():
            if t.connects_to is None:
                continue
            if d.opposite in t.connects_to:
                must.add(d)
            else:  # not connect
                if d in can:
                    can.remove(d)

        if len(must) > 2:
            return set()
        if len(can) < 2:
            return set()

        o = set()
        for d_ in itertools.combinations(can - must, 2-len(must)):
            d = must | set(d_)
            o.add(Tile.from_directions(d))
        return o

    def is_compatible_neighbor(self, neighbour_location: Direction, neighbour: Tile) -> bool:
        """
        Is this tile compatible with tile neighbour at neighbour_location?
        # We are compatible if either:
        #  - we connect to our neighbour and it connects to us
        #  - wo don't connect to our neighbour and it doesn't connect to us
        """
        if self == Tile.E:
            # any neighbour is compatible with us being unknown
            return True
        if neighbour == Tile.E:
            # any tile is compatible with an unknown neighbour
            return True

        we_connect_to = self.connects_to
        they_connect_to = neighbour.connects_to
        assert we_connect_to is not None
        assert they_connect_to is not None

        we_connect = neighbour_location in we_connect_to
        they_connect = neighbour_location.opposite in they_connect_to
        return not (we_connect ^ they_connect)

    @functools.lru_cache(maxsize=4)
    def compatible_neighbour(self, neighbour_location: Direction) -> set[Tile]:
        """
        Returns the acceptable tiles in location neighbour_location
        """
        assert self != Tile.E
        assert self != Tile.O
        assert self.connects_to is not None
        we_connect = neighbour_location in self.connects_to
        opposite = neighbour_location.opposite
        candidates = set()
        for t in Tile:
            if t is Tile.E or t is Tile.O:
                # Only return traces
                continue
            assert t.connects_to is not None

            they_connect = opposite in t.connects_to
            if not (we_connect ^ they_connect):
                candidates.add(t)
        return candidates

    def other_direction(self, dir: Direction) -> Direction|None:
        if self == Tile.O:
            raise ValueError("Can't go throug obstruction")
        if self == Tile.E:
            return None
        assert self.connects_to is not None
        o = self.connects_to - {dir}
        if len(o) != 1:
            raise ValueError(f"Can't come in to tile {self} from {dir}")
        return next(iter(o))

class Pcb:
    def __init__(self, pcb: np.ndarray):
        self._pcb = pcb
        self._to_check = set([
            (i, j)
            for i in range(self._pcb.shape[0])
            for j in range(self._pcb.shape[1])
        ])

    def print(self, highlight: tuple[int, int]|None = None) -> None:
        for row in range(self._pcb.shape[0]):
            for col in range(self._pcb.shape[1]):
                if (row, col) == highlight:
                    print("\033[7m", end="")
                print(Tile(self._pcb[row, col]).unicode, end="")
                if (row, col) == highlight:
                    print("\033[0m", end="")
            print()

    def __getitem__(self, i):
        return self._pcb[i]

    def __setitem__(self, i, value):
        self._pcb[i] = value
        for n in tuple_tools.adjacent_positions(i):
            if tuple_tools.index_in_range(n, self._pcb.shape):
                self._to_check.add(n)

    @property
    def full_trace_length(self) -> int:
        l = 0
        with np.nditer(self._pcb, op_flags=['readonly']) as it:
            for t in it:
                if t != "#":
                    l += 1
        return l

    @property
    def unknown_tiles(self) -> int:
        l = 0
        with np.nditer(self._pcb, op_flags=['readonly']) as it:
            for t in it:
                if t == ".":
                    l += 1
        return l

    def copy(self) -> Pcb:
        return Pcb(self._pcb.copy())

    def _tile_from_neighbours(self, coord: tuple[int, int]|None) -> set[Tile]:
        neighbours = {}
        for d in [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]:
            n = d.apply_to(coord)
            if tuple_tools.index_in_range(n, self._pcb.shape):
                n = Tile(self._pcb[n])
            else:
                n = Tile.O
            neighbours[d.name.lower()] = n
        neighbours = NeighbourTiles(**neighbours)

        return Tile.from_neighbours(neighbours)

    def fill_in_certainties(self) -> None:
        while self._to_check:
            prev_to_check = self._to_check
            self._to_check = set()
            for c in prev_to_check:
                if self._pcb[c] != '.':
                    continue

                o = self._tile_from_neighbours(c)
                if len(o) == 0:
                    raise ValueError(f"Invalid PCB: {c} has no valid tile")
                elif len(o) == 1:
                    self[c] = next(iter(o)).value

    def _trace_neighbours(self, coord: tuple[int, int]) -> dict[Direction, tuple[int, int]]:
        if self._pcb[coord] in '#.':
            raise ValueError('not a trace')
        tile = Tile(self._pcb[coord])
        assert tile.connects_to is not None  # not # or .
        directions = tile.connects_to
        assert len(directions) == 2
        return {
            d: d.apply_to(coord)
            for d in directions
        }

    def _trace(self, coord: tuple[int, int]) -> list[tuple[int, int]]:
        """
        Returns the full trace where tile at `coord` is part of.
        Either the trace forms a cycle; in that case `return[0] == return[-1]`
        Or the trace has open ends. In this case, the return value includes
        both empty tiles at the end of the trace.
        """
        directions = self._trace_neighbours(coord)

        trace = [coord]
        for i, start_dir in enumerate(directions.keys()):
            if i == 0:
                op = lambda p: trace.append(p)
            else:
                op = lambda p: trace.insert(0, p)

            p = coord
            d = start_dir
            while True:
                p = d.apply_to(p)
                if p == coord:  # cycle
                    op(p)
                    return trace  # don't do other direction
                t = Tile(self._pcb[p])
                d = t.other_direction(d.opposite)
                if d is None:  # empty cell
                    op(p)
                    break
                op(p)
        return trace

    def _traces(self) -> list[list[tuple[int, int]]]:
        pcb_to_trace_map = np.full(self._pcb.shape, -2, dtype=int)
        traces = {}
        with np.nditer(self._pcb, flags=["multi_index"], op_flags=["readonly"]) as it:
            for t in it:
                if pcb_to_trace_map[it.multi_index] >= -1:
                    continue
                if t == '#':
                    pcb_to_trace_map[it.multi_index] = -1
                elif t == '.':
                    pcb_to_trace_map[it.multi_index] = -1
                else:
                    trace = self._trace(it.multi_index)
                    for s in trace:
                        pcb_to_trace_map[s] = len(traces)
                    traces[len(traces)] = trace
        # TODO: cache this?
        return list(traces.values())

    def _is_valid(self) -> int:
        try:
            self.fill_in_certainties()
        except ValueError:
            return 0

        for trace in self._traces():
            if trace[0] == trace[-1]:  # cycle
                if len(trace) == self.full_trace_length+1:
                    return 2
                else:
                    return 0

        return 1

    def _explore(self, trace: list[tuple[int, int]], side: typing.Literal[0, -1] = 0, depth: int = 1) -> bool:
        """
        Explore the options for continuing the given trace.
        A trace has 2 sides. You can pick the `side` as either 0 (try to continue at the start of the list)
        or -1 (try to continue at the end of the list)

        Returns True if at least one valid option exists.
        """
        if depth == 0:
            return True

        opts = self._tile_from_neighbours(trace[side])
        valid_opts = []
        for o in opts:
            new_pcb = self.copy()
            new_pcb[trace[side]] = o.value
            if not new_pcb._is_valid():
                continue
            # else: valid

            # Re-trace. _is_valid() calls .fill_in_certainties(), and may have
            # extended our trace beyond trace[0]
            new_trace = new_pcb._trace(trace[side])
            if new_trace[0] == new_trace[-1]:  # cycle, nothing to extend
                valid_opts.append(o.value)
                continue

            i = new_trace.index(trace[side])
            before_side = side + 1 + 2*side
            if trace[before_side] == new_trace[i+1]:  # forward
                next_partial_trace = new_trace[0:2]
            elif trace[before_side] == new_trace[i-1]:  # backward
                next_partial_trace = new_trace[-2:][::-1]
            else:
                raise AssertionError("expected partial trace to be part of longer trace")

            if new_pcb._explore(next_partial_trace, 0, depth-1):
                valid_opts.append(o.value)  # don't append o; o is changed in the for loop

        if len(valid_opts) == 0:
            return False
        elif len(valid_opts) == 1:
            self[trace[side]] = valid_opts[0]
            self.fill_in_certainties()
        return True


    def explore(self):
        traces = self._traces()
        for i, trace in enumerate(traces):
            print(f"Exploring {i}/{len(traces)}")
            self._explore(trace, 0)
            #self._explore(trace, -1)

    def price(self) -> int:
        total_cost = 0
        with np.nditer(self._pcb, flags=["multi_index"], op_flags=['readonly']) as it:
            for t in it:
                base_cost = Tile(t).cost
                position_factor = 1 + it.multi_index[0] + 1000*it.multi_index[1]
                total_cost += base_cost * position_factor
        return total_cost

with open(INPUT, "r") as f:
    pcb = [list(line.strip()) for line in f.readlines()]
    pcb = np.array(pcb)
    pcb = Pcb(pcb)
pcb.print()
print(f"{pcb.unknown_tiles} unknown tiles")
print()

pcb.fill_in_certainties()
pcb.print()
print(f"{pcb.unknown_tiles} unknown tiles after certainties")
print()

while pcb.unknown_tiles > 0:
    pcb.explore()
    pcb.fill_in_certainties()
    pcb.print()
    print(f"{pcb.unknown_tiles} unknown tiles after exploration")

print(pcb.price())
