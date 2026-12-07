from pprint import pprint

from tools import tuple_tools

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

    def resolve(self, others: dict[str, Instruction]) -> tuple[int, int]:
        """
        May raise KeyError if a needed other is not available (yet)
        """
        raise NotImplementedError()

class IsAtInstruction(Instruction):
    def __init__(self, coords: tuple[int, int]):
        self.coords = coords

    def __repr__(self) -> str:
        return f"is at {self.coords}"

    def resolve(self, others: dict[str, Instruction]) -> tuple[int, int]:
        return self.coords

class IsFromInstruction(Instruction):
    def __init__(self, relative_coords: tuple[int, int], other_point: str):
        self.relative_coords = relative_coords
        self.other_point = other_point

    def __repr__(self) -> str:
        return f"is {self.relative_coords} from {self.other_point}"

    def resolve(self, others: dict[str, Instruction]) -> tuple[int, int]:
        o = others[self.other_point].resolve(others)
        return tuple_tools.tuple_add(o, self.relative_coords)

class BetweenInstruction(Instruction):
    def __init__(self, a: str, b: str):
        self.a = a
        self.b = b

    def __repr__(self) -> str:
        return f"is between {self.a} and {self.b}"

    def resolve(self, others: dict[str, Instruction]) -> tuple[int, int]:
        a = others[self.a].resolve(others)
        b = others[self.b].resolve(others)
        return (
            int((a[0] + b[0]) // 2),
            int((a[1] + b[1]) // 2),
        )


instructions = {}
with open("input.txt", "r") as file:
    for line in file:
        l, instr = Instruction.parse(line.strip())
        instructions[l] = instr

pprint(instructions)
print(instructions['SHOVEL'].resolve(instructions))
