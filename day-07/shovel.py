#! /usr/bin/env python

import sys

lines = []
for line in sys.stdin:
    lines.append(line.rstrip("\n"))


class Position:
    label: str
    text: str
    position: complex | None = None

    def __init__(self, text: str) -> None:
        self.text = text

    def depends(self) -> tuple[str]:
        raise NotImplementedError

    def compute(self):
        pass

    def evaluate(self):
        for p in self.depends():
            positions[p].evaluate()
        self.compute()
        return self.position


class Absolute(Position):

    def __init__(self, text: str) -> None:
        super().__init__(text)
        self.label, _, tmp = self.text.partition(" is at ")
        x, y = (int(i) for i in tmp.split(","))
        self.position = x + y * 1j

    def depends(self) -> set[str]:
        return set()


class Relative(Position):
    to: str
    vector: complex

    def __init__(self, text: str) -> None:
        super().__init__(text)
        self.label, _, tmp, _, self.to = self.text.split()
        x, y = (int(i) for i in tmp.split(","))
        self.vector = x + y * 1j

    def depends(self) -> set[str]:
        return {self.to}

    def compute(self):
        self.position = positions[self.to].position + self.vector


class Middle(Position):
    segment: tuple[str]

    def __init__(self, text: str) -> None:
        super().__init__(text)
        self.label, _, tmp = self.text.partition(" is between ")
        self.segment = tmp.split(" and ")

    def depends(self) -> set[str]:
        return set(self.segment)

    def compute(self):
        self.position = sum(positions[p].position for p in self.segment) / 2


def to_tuple(z: complex) -> str:
    return f"{z.real:.0f},{z.imag:.0f}"


positions = {}
for l in lines:
    if " is at " in l:
        tmp = Absolute(l)
    elif " from " in l:
        tmp = Relative(l)
    elif " is between " in l:
        tmp = Middle(l)
    else:
        raise ValueError
    positions[tmp.label] = tmp


a = positions["SHOVEL"].evaluate()
print("Part 1:", to_tuple(a))


# Use Z3 to solve Part 2...
