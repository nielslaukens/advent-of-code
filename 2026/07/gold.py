import math
import typing
from pprint import pprint

import numpy as np

from tools import tuple_tools


class FullInstruction:
    def __init__(self, point: str, instr: Instruction):
        self.point = point
        self.instr = instr

    def __repr__(self) -> str:
        return f"{self.point} {self.instr}"

    def mentions(self, point: str) -> Instruction | None:
        if self.point == point:
            return self.instr
        if isinstance(self.instr, IsAtInstruction):
            return None
        elif isinstance(self.instr, IsFromInstruction):
            if point == self.instr.ref:
                return IsFromInstruction(self.point, tuple_tools.tuple_neg(self.instr.offset))
        elif isinstance(self.instr, BetweenInstruction):
            if point == self.instr.a:
                return TwiceInstruction(self.instr.b, self.point)
            elif point == self.instr.b:
                return TwiceInstruction(self.instr.a, self.point)
        else:
            raise RuntimeError(f"Invalid instruction: {self.instr}")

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

class TwiceInstruction(Instruction):
    def __init__(self, a: str, b: str):
        self.a = a
        self.b = b

    def __repr__(self) -> str:
        return f"is twice {self.a}->{self.b}"

    def __hash__(self) -> int:
        return hash((self.a, self.b))

    def __eq__(self, other) -> bool:
        if isinstance(other, TwiceInstruction):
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

pprint(instructions)
name_to_index = {}
A = np.zeros((0, 0))
B = np.zeros((0,))
def lookup_name(name: str) -> int:
    global A
    try:
        return name_to_index[name]
    except KeyError:
        name_to_index[name] = len(name_to_index)
        if A.shape[0] == 0:
            A = np.zeros((0, 2*len(name_to_index)))
        else:
            A = np.hstack((A, np.zeros((A.shape[0], 2))))
        return name_to_index[name]

for fi in instructions:
    i_p = lookup_name(fi.point)
    if isinstance(fi.instr, IsAtInstruction):
        pass
    elif isinstance(fi.instr, IsFromInstruction):
        i_ref = lookup_name(fi.instr.ref)
    elif isinstance(fi.instr, BetweenInstruction):
        i_a = lookup_name(fi.instr.a)
        i_b = lookup_name(fi.instr.b)

    A_row_pair = np.zeros((2, A.shape[1]))
    B_row_pair = np.zeros((2,))

    A_row_pair[0, 2*i_p + 0] = 1  # x
    A_row_pair[1, 2*i_p + 1] = 1  # y

    if isinstance(fi.instr, IsAtInstruction):
        B_row_pair[0] = fi.instr.coords[0]
        B_row_pair[1] = fi.instr.coords[1]
    elif isinstance(fi.instr, IsFromInstruction):
        A_row_pair[0, 2*i_ref+0] = -1
        A_row_pair[1, 2*i_ref+1] = -1
        B_row_pair[0] = fi.instr.offset[0]
        B_row_pair[1] = fi.instr.offset[1]
    elif isinstance(fi.instr, BetweenInstruction):
        A_row_pair[0, 2*i_a+0] = -0.5
        A_row_pair[1, 2*i_a+1] = -0.5
        A_row_pair[0, 2*i_b+0] = -0.5
        A_row_pair[1, 2*i_b+1] = -0.5

    A = np.vstack((A, A_row_pair))
    B = np.hstack((B, B_row_pair))

print(A)
print(B)

X = np.linalg.pinv(A) @ B
print(name_to_index)
print(X)

print(f"X: {int(round(X[2*name_to_index['X']], 0))},{int(round(X[2*name_to_index['X']+1], 0))}")
