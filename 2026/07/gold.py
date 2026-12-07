from pprint import pprint

from tools import tuple_tools, tree


class FullInstruction:
    def __init__(self, point: str, instr: Instruction):
        self.point = point
        self.instr = instr

    def __repr__(self) -> str:
        return f"{self.point} {self.instr}"

class Instruction:
    pass

class IsAtInstruction(Instruction):
    def __init__(self, coords: tuple[int, int]):
        self.coords = coords

    def __repr__(self) -> str:
        return f"is at {self.coords}"

    def __hash__(self) -> int:
        return hash(self.coords)

    def __eq__(self, other) -> bool:
        if isinstance(other, IsAtInstruction):
            return self.coords == other.coords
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

    def __hash__(self) -> int:
        return hash((self.a, self.b))

    def __eq__(self, other) -> bool:
        if isinstance(other, BetweenInstruction):
            return self.a == other.a and self.b == other.b
        return False

class IsFromInstruction(Instruction):
    def __init__(self, ref: str, offset: tuple[int, int]):
        self.ref = ref
        self.offset = offset

    def __repr__(self) -> str:
        return f"is {self.offset} from {self.ref}"

    def __hash__(self) -> int:
        return hash((self.ref, self.offset))

    def __eq__(self, other) -> bool:
        if isinstance(other, IsFromInstruction):
            return self.ref == other.ref and self.offset == other.offset
        return False

def parse(instruction: str) -> FullInstruction:
    point, rest = instruction.split(" is ")
    if rest.startswith('at '):
        rest = tuple([
            int(_)
            for _ in rest[3:].split(',')
        ])
        return FullInstruction(point, IsAtInstruction(rest))

    if rest.startswith('between '):
        rest = rest[8:].split(' and ')
        return FullInstruction(point, BetweenInstruction(rest[0], rest[1]))

    if ' from ' in rest:
        c, o = rest.split(' from ')
        c = tuple([
            int(_)
            for _ in c.split(',')
        ])
        return FullInstruction(point, IsFromInstruction(o, c))
    raise RuntimeError(f"Invalid instruction: {rest}")

instructions: list[FullInstruction] = []
with open("input.txt", "r") as file:
    for line in file:
        fi = parse(line.strip())
        instructions.append(fi)


rev_map = {}
for i in instructions:
    rev_map.setdefault(i.instr, []).append(i.point)
for instr, point_list in rev_map.items():
    for i in point_list:
        for j in point_list:
            if i != j:
                instructions.append(FullInstruction(i, IsFromInstruction(j, (0, 0))))

coords: dict[str, tuple[int, int]] = {}
rel_coords: dict[str, dict[str, tuple[int, int]]] = {}
changed = 1
def set_coords(point: str, c: tuple[int, int]):
    global changed
    if point in coords:
        if c != coords[point]:
            raise ValueError("mismatched duplicates")
        return
    changed += 1
    coords[point] = c
def _set_rel_coords(point: str, ref: str, offset: tuple[int, int]):
    global changed
    if point in rel_coords:
        if ref in rel_coords[point]:
            if offset != rel_coords[point][ref]:
                raise ValueError("mismatched duplicates")
            return
    changed += 1
    rel_coords.setdefault(point, {})
    rel_coords[point][ref] = offset
def set_rel_coords(point: str, ref: str, offset: tuple[int, int]):
    _set_rel_coords(point, ref, offset)
    _set_rel_coords(ref, point, tuple_tools.tuple_neg(offset))


while changed:
    changed = 0
    for fi in instructions:
        if isinstance(fi.instr, IsAtInstruction):
            set_coords(fi.point, fi.instr.coords)

        elif isinstance(fi.instr, IsFromInstruction):
            if fi.instr.ref in coords:
                set_coords(fi.point, tuple_tools.tuple_add(
                    coords[fi.instr.ref],
                    fi.instr.offset,
                ))
            elif fi.point in coords:
                set_coords(fi.instr.ref, tuple_tools.tuple_add(
                    coords[fi.point],
                    tuple_tools.tuple_neg(fi.instr.offset)
                ))
            else:
                set_rel_coords(fi.point, fi.instr.ref, fi.instr.offset)

        elif isinstance(fi.instr, BetweenInstruction):
            if fi.instr.a in coords and fi.instr.b in coords:
                set_coords(fi.point, (
                    int((coords[fi.instr.a][0] + coords[fi.instr.b][0]) // 2),
                    int((coords[fi.instr.a][1] + coords[fi.instr.b][1]) // 2),
                ))
            elif fi.point in coords and fi.instr.a in coords:
                d = tuple_tools.tuple_sub(coords[fi.point], coords[fi.instr.a])
                set_coords(fi.instr.b, tuple_tools.tuple_add(
                    tuple_tools.tuple_add(
                        coords[fi.instr.a],
                        d), d)
                    )
            elif fi.point in coords and fi.instr.b in coords:
                d = tuple_tools.tuple_sub(coords[fi.point], coords[fi.instr.b])
                set_coords(fi.instr.a, tuple_tools.tuple_add(
                    tuple_tools.tuple_add(
                        coords[fi.instr.b],
                        d), d)
                    )

            # TODO: can we prove that a == b? then point == a == b
            # or rather: can we prove that a+f == c, and that b+f == c
            link = find_link(fi.instr.a, fi.instr.b)

        else:
            print(fi)

RED = '\u001b[31m'
RESET = '\u001b[0m'
for fi in instructions:
    if isinstance(fi.instr, IsAtInstruction):
        pass
    elif isinstance(fi.instr, IsFromInstruction):
        pic = fi.point in coords
        ric = fi.instr.ref in coords
        if pic and ric:
            pass
        # elif not pic and not ric:
        #     pass
        else:
            print(f"{RED if pic else ""}{fi.point}{RESET} is {fi.instr.offset} from {RED if ric else ""}{fi.instr.ref}{RESET}")
    elif isinstance(fi.instr, BetweenInstruction):
        pic = fi.point in coords
        aic = fi.instr.a in coords
        bic = fi.instr.b in coords
        if pic and aic and bic:
            pass
        # elif not pic and not aic and not bic:
        #     pass
        else:
            print(f"{RED if pic else ""}{fi.point}{RESET} is between "
                  f"{RED if aic else ""}{fi.instr.a}{RESET} and "
                  f"{RED if bic else ""}{fi.instr.b}{RESET}")
    else:
        raise RuntimeError("unreachable")

points = set()
for fi in instructions:
    points.add(fi.point)
    if isinstance(fi.instr, IsAtInstruction):
        pass
    elif isinstance(fi.instr, IsFromInstruction):
        points.add(fi.instr.ref)
    elif isinstance(fi.instr, BetweenInstruction):
        points.add(fi.instr.a)
        points.add(fi.instr.b)
    else:
        raise RuntimeError("unreachable")
print(f"found {len(coords)} of {len(points)}")

print(coords['X'])
