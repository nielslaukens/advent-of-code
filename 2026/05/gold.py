from pprint import pprint

from tools import tree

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

    def do(self, display: int) -> int:
        raise NotImplementedError()

    def do_limit(self, display: int) -> int:
        would_be = self.do(display)
        if would_be >= 10000:
            return display
        return would_be

class NumberButton(Button):
    def __init__(self, number: int):
        self.number = number

    def __repr__(self) -> str:
        return f"[{self.number}]"

    def do(self, display: int) -> int:
        return 10*display + self.number

class MultiplyButton(Button):
    def __init__(self, number: int):
        self.number = number

    def __repr__(self) -> str:
        return f"[*{self.number}]"

    def do(self, display: int) -> int:
        return display * self.number

class DivideButton(Button):
    def __init__(self, number: int):
        self.number = number

    def __repr__(self) -> str:
        return f"[/{self.number}]"

    def do(self, display: int) -> int:
        return int(display // self.number)

class ReplaceButton(Button):
    def __init__(self, replace: int, by: int):
        self.replace = str(replace)
        self.by = str(by)

    def __repr__(self) -> str:
        return f"[{self.replace}->{self.by}]"

    def do(self, display: int) -> int:
        return int(str(display).replace(self.replace, self.by))

class OctalButton(Button):
    def __init__(self):
        pass

    def __repr__(self) -> str:
        return f"[oct]"

    def do(self, display: int) -> int:
        return int(f"{display:o}")

class BackspaceButton(Button):
    def __init__(self):
        pass

    def __repr__(self) -> str:
        return f"[bksp]"

    def do(self, display: int) -> int:
        return int(display // 10)


with open('input.txt', 'r') as file:
    buttons = file.readlines()
    assert len(buttons) == 1
    buttons = buttons[0].strip().split(' ')
    buttons = [
        Button.parse(b)
        for b in buttons
    ]

def do_buttons(buttons: list[Button]) -> int:
    display = 0
    for button in buttons:
        new_display = button.do_limit(display)
        #print(f"{display} {button} => {new_display}")
        display = new_display
    return display

possible_displays = {}

it = tree.TraverseTreeBreathFirst([], lambda node: [[*node, b] for b in buttons])
for node in it:
    display = do_buttons(node)
    print(f"{node} => {display}")
    if display in possible_displays:
        it.dont_descend_into_current_node()
    else:
        possible_displays[display] = node

pprint(possible_displays)
print(sum(possible_displays.keys()))
