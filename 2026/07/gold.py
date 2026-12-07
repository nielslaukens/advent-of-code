import typing
from pprint import pprint

from tools import tuple_tools
from tools.graph import NodeId

class Instruction:
    @classmethod
    def parse(cls, instruction: str) -> tuple[str, Instruction]:
        point, rest = instruction.split(" is ")
        if rest.startswith('at '):
            rest = tuple([
                int(_)
                for _ in rest[3:].split(',')
            ])
            return point, IsAtInstruction(rest)
        if rest.startswith('between '):
            rest = rest[8:].split(' and ')
            return point, BetweenInstruction(rest[0], rest[1])
        if ' from ' in rest:
            c, o = rest.split(' from ')
            c = tuple([
                int(_)
                for _ in c.split(',')
            ])
            return point, IsFromInstruction(c, o)
        raise RuntimeError(f"Invalid instruction: {rest}")

    def dependencies(self) -> set[str]:
        raise NotImplementedError()

    def _resolve(self, dependencies: dict[str, tuple[int, int]]) -> tuple[int, int]:
        raise NotImplementedError()


class IsAtInstruction(Instruction):
    def __init__(self, coords: tuple[int, int]):
        self.coords = coords

    def __repr__(self) -> str:
        return f"is at {self.coords}"

    def dependencies(self) -> set[str]:
        return set()

    def _resolve(self, dependencies: dict[str, tuple[int, int]]) -> tuple[int, int]:
        return self.coords

    def __hash__(self) -> int:
        return hash(self.coords)

    def __eq__(self, other) -> bool:
        if isinstance(other, IsAtInstruction):
            return self.coords == other.coords
        return False

class IsFromInstruction(Instruction):
    def __init__(self, relative_coords: tuple[int, int], other_point: str):
        self.relative_coords = relative_coords
        self.other_point = other_point

    def __repr__(self) -> str:
        return f"is {self.relative_coords} from {self.other_point}"

    def dependencies(self) -> set[str]:
        return {self.other_point}

    def _resolve(self, dependencies: dict[str, tuple[int, int]]) -> tuple[int, int]:
        o = dependencies[self.other_point]
        return tuple_tools.tuple_add(o, self.relative_coords)

    def __hash__(self) -> int:
        return hash((self.relative_coords, self.other_point))

    def __eq__(self, other) -> bool:
        if isinstance(other, IsFromInstruction):
            return self.relative_coords == other.relative_coords and self.other_point == other.other_point
        return False

class BetweenInstruction(Instruction):
    def __init__(self, a: str, b: str):
        if a <= b:
            self.a = a
            self.b = b
        else:
            self.a = b
            self.b = a

    def __repr__(self) -> str:
        return f"is between {self.a} and {self.b}"

    def dependencies(self) -> set[str]:
        return {self.a, self.b}

    def _resolve(self, dependencies: dict[str, tuple[int, int]]) -> tuple[int, int]:
        a = dependencies[self.a]
        b = dependencies[self.b]
        return (
            int((a[0] + b[0]) // 2),
            int((a[1] + b[1]) // 2),
        )

    def __hash__(self) -> int:
        return hash((self.a, self.b))

    def __eq__(self, other) -> bool:
        if isinstance(other, BetweenInstruction):
            return self.a == other.a and self.b == other.b
        return False

class TwiceInstruction(Instruction):
    """
    a + 2*(b-a)
    """
    def __init__(self, a: str, b: str):
        self.a = a
        self.b = b

    def __repr__(self) -> str:
        return f"is twice {self.a}->{self.b}"

    def dependencies(self) -> set[str]:
        return {self.a, self.b}

    def _resolve(self, dependencies: dict[str, tuple[int, int]]) -> tuple[int, int]:
        a = dependencies[self.a]
        b = dependencies[self.b]
        d = tuple_tools.tuple_sub(b, a)
        return tuple_tools.tuple_add(
            tuple_tools.tuple_add(a, d),
            d
        )

    def __hash__(self) -> int:
        return hash((self.a, self.b))

    def __eq__(self, other) -> bool:
        if isinstance(other, TwiceInstruction):
            return self.a == other.a and self.b == other.b
        return False

instructions: dict[str, list[Instruction]] = {}
with open("input.txt", "r") as file:
    for line in file:
        l, instr = Instruction.parse(line.strip())
        instructions.setdefault(l, [])
        instructions[l].append(instr)

#pprint(instructions)
#print(instructions['X'].resolve(instructions))
# This doesn't work; X refers to points that are unknown/unlisted

# Convert A is (x,y) from B
# into B is (-x, -y) from A
# and add those:
new_items = {}
for point, insts in instructions.items():
    for instr in insts:
        if isinstance(instr, IsFromInstruction):
            new_items.setdefault(instr.other_point, [])
            new_items[instr.other_point].append(IsFromInstruction(
                tuple_tools.tuple_neg(instr.relative_coords),
                point)
            )
for point, new_instr in new_items.items():
    instructions.setdefault(point, [])
    instructions[point].extend(new_instr)

# Convert A is between B and C
# into "B is twice C->A" and "C is twice B->A"
new_items = {}
for point, insts in instructions.items():
    for instr in insts:
        if isinstance(instr, BetweenInstruction):
            new_items.setdefault(instr.a, [])
            new_items[instr.a].append(TwiceInstruction(
                instr.b,
                point,
            ))
            new_items.setdefault(instr.b, [])
            new_items[instr.a].append(TwiceInstruction(
                instr.a,
                point,
            ))
for point, new_instr in new_items.items():
    instructions.setdefault(point, [])
    instructions[point].extend(new_instr)


# link points with the same instructions
equivalent_points = {}
for point, instruction in instructions.items():
    for i in instruction:
        equivalent_points.setdefault(i, set())
        equivalent_points[i].add(point)
for instr, points in equivalent_points.items():
    for i in points:
        for j in points:
            if i != j:
                instructions[i].append(IsFromInstruction((0, 0), j))

def resolve_dependencies(
        start_node: NodeId,
        dependencies: typing.Callable[[NodeId], typing.Iterable[typing.Iterable[NodeId]]],
        forbidden: set[NodeId] = None,
) -> list[NodeId]:
    """
    Resolve dependencies from `start_node`.
    Dependencies are given in 2 levels:
     1. the first level is on OR dependency
     2. the nested level is an AND dependency
    {"a": [["b"], ["c", "d"]]} means that "a" depends on either "b", or on "c" and "d".

    forbidden NodeIds are, well, forbidden (e.g. because they would cause a loop)

    Returns the order in which to "build" the nodes (i.e. from leaf towards start_node).
    """
    print(f"resolve_dependencies({start_node}, forbidden={forbidden})")
    print(f"    {start_node}: {instructions.get(start_node)}")
    if forbidden is None:
        forbidden = set()

    start_node_deps = dependencies(start_node)
    if len(start_node_deps) == 0:
        print(f"    {start_node}: leaf")
        return [start_node]
    for option in start_node_deps:
        has_forbidden = False
        for dep in option:
            if dep in forbidden:
                has_forbidden = True
                break
        if has_forbidden:
            print(f"   {start_node} -> {option} forbidden")
            continue

        # else:
        print(f"   {start_node} -> {option}")
        try:
            depdep = []
            for dep in option:
                depdep.extend(resolve_dependencies(dep, dependencies, forbidden | {start_node}))
            return [*depdep, start_node]
        except KeyError:
            pass

    raise KeyError("unsolvable")


resolve_dependencies('X', lambda point: [i.dependencies() for i in instructions[point]])
