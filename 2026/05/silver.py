from pprint import pprint

class Button:
    @classmethod
    def parse(cls, inp: str) -> Button:
        assert inp[0] == '[' and inp[-1] == ']'
        inp = inp[1:-1]
        if inp[0] == '*':
            assert len(inp) == 2
            return MultiplyButton(int(inp[1:]))
        elif inp[0] == '/':
            assert len(inp) == 2
            return DivideButton(int(inp[1:]))
        elif inp[1:3] == '->':
            assert len(inp) == 4
            return ReplaceButton(int(inp[0]), int(inp[3]))
        elif inp == "oct":
            return OctalButton()
        elif inp == "bksp":
            return BackspaceButton()
        else:
            assert len(inp) == 1
            return NumberButton(int(inp))

    def do(self, number: int) -> int:
        raise NotImplementedError()

class NumberButton(Button):
    def __init__(self, number: int):
        self.number = number

    def __str__(self) -> str:
        return f"[{self.number}]"

    def do(self, number: int) -> int:
        return 10*number + self.number

class MultiplyButton(Button):
    def __init__(self, number: int):
        self.number = number

    def __str__(self) -> str:
        return f"[*{self.number}]"

    def do(self, number: int) -> int:
        return number * self.number

class DivideButton(Button):
    def __init__(self, number: int):
        self.number = number

    def __str__(self) -> str:
        return f"[/{self.number}]"

    def do(self, number: int) -> int:
        return int(number // self.number)

class ReplaceButton(Button):
    def __init__(self, replace: int, by: int):
        self.replace = str(replace)
        self.by = str(by)

    def __str__(self) -> str:
        return f"[{self.replace}->{self.by}]"

    def do(self, number: int) -> int:
        return int(str(number).replace(self.replace, self.by))

class OctalButton(Button):
    def __init__(self):
        pass

    def __str__(self) -> str:
        return f"[oct]"

    def do(self, number: int) -> int:
        return int(f"{number:o}")

class BackspaceButton(Button):
    def __init__(self):
        pass

    def __str__(self) -> str:
        return f"[bksp]"

    def do(self, number: int) -> int:
        return int(number // 10)


with open('input.txt', 'r') as file:
    buttons = file.readlines()
    assert len(buttons) == 1
    buttons = buttons[0].strip().split(' ')
    buttons = [
        Button.parse(b)
        for b in buttons
    ]

possible_displays = {}

def branch_out(start_display: int, limit: int = 1, history: str = ""):
    for button in buttons:
        new_display = button.do(start_display)
        possible_displays[new_display] = f"{history} {button}"
        if limit-1:
            branch_out(new_display, limit-1, f"{history} {button}")

branch_out(0, 3)

pprint(possible_displays)
print(sum(possible_displays.keys()))
