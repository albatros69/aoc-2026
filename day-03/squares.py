#! /usr/bin/env python

import sys

lines = []
for line in sys.stdin:
    lines.append(line.rstrip("\n"))

max_size = len(lines)
forrest = {x + y * 1j: c for y, l in enumerate(lines) for x, c in enumerate(l) if c == "#"}


def is_square_p1(corner: complex, size: int) -> bool:
    return size > 0 and all(
        forrest.get(p, ".") == "#" for p in (corner + size * x for x in (0, 1, 1j, 1 + 1j))
    )


print(
    "Part 1:",
    sum(
        is_square_p1(p, size)
        for p in forrest
        for size in range(1, max_size - int(max(p.real, p.imag)))
    ),
)


def rotate(c1: complex, c2: complex) -> tuple[complex, complex]:
    c = (c1 + c2) / 2
    return (c + 1j * (c1 - c), c + 1j * (c2 - c))


forrest_p2 = [
    x + y * 1j for y, l in enumerate(lines) for x, c in enumerate(l) if c == "#"
]


def is_square_p2(corner: complex, other: complex) -> bool:
    return (corner.real < other.real or corner.imag < other.imag) and all(
        p in forrest_p2 for p in rotate(corner, other)
    )


print(
    "Part 2:",
    sum(
        is_square_p2(p, o)
        for i, p in enumerate(forrest_p2)
        for o in forrest_p2[i + 1 :]
    )
    // 2,
)
