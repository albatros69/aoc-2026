#! /usr/bin/env python

import sys
from itertools import product

lines = []
for line in sys.stdin:
    lines.append(line.rstrip("\n"))


class Command:
    text: str

    def __init__(self, text: str):
        self.text = text

    def apply(self, value: str) -> str:
        raise NotImplementedError


class Append(Command):

    def apply(self, value):
        return value + self.text


class Multiply(Command):
    val: int

    def __init__(self, text):
        super().__init__(text)
        self.val = int(self.text)

    def apply(self, value):
        return str(int(value) * self.val)


class Divide(Command):
    val: int

    def __init__(self, text):
        super().__init__(text)
        self.val = int(self.text)

    def apply(self, value):
        return str(int(value) // self.val)


class Replace(Command):
    old: str
    new: str

    def __init__(self, text):
        super().__init__(text)
        self.old, _, self.new = self.text.partition("->")

    def apply(self, value):
        return value.replace(self.old, self.new)


class Octal(Command):

    def apply(self, value):
        return f"{int(value):o}"


class BackSpace(Command):

    def apply(self, value):
        return value[:-1] or "0"


class Button:
    command: Command

    def __init__(self, command: str):
        if command.startswith("*"):
            self.command = Multiply(command[1:])
        elif command.startswith("/"):
            self.command = Divide(command[1:])
        elif "->" in command:
            self.command = Replace(command)
        elif command == "oct":
            self.command = Octal(command)
        elif command == "bksp":
            self.command = BackSpace(command)
        else:
            self.command = Append(command)


class MicroWave:

    display: str = "0"
    commands: list[Button]

    def __init__(self, command_list: list[str]):
        self.commands = [Button(c.strip("[]")) for c in command_list]

    def apply(self) -> int:
        for b in self.commands:
            self.display = b.command.apply(self.display)
        return int(self.display)


# for l in lines: # for test1
#     print(f"{MicroWave(l.split()).apply()}: {l}")
all_cmds = lines[0].split()
print(
    "Part 1:",
    sum(
        set(
            MicroWave(cmds).apply()
            for i in range(4)
            for cmds in product(all_cmds, repeat=i)
        )
    ),
)

all_buttons = [Button(c.strip("[]")) for c in all_cmds]

queue = [("0", 0)]
seen = {"0"}
while queue:
    val, cpt = queue.pop()

    if cpt >= 3:
        continue

    for b in all_buttons:
        result = b.command.apply(val)
        if result not in seen:
            seen.add(result)
        if cpt < 3:
            queue.append((result, cpt + 1))

print("Part 1(bis):", sum(set(int(v) for v in seen)))

queue = ["0"]
seen = {0}
while queue:
    val = queue.pop()

    for b in all_buttons:
        result = b.command.apply(val)
        if int(result) not in seen and len(result) <= 4:
            seen.add(int(result))
            queue.append(result)

print("Part 2:", sum(seen))
