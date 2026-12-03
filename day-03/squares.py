#! /usr/bin/env python

import sys

lines = []
for line in sys.stdin:
    lines.append(line.rstrip("\n"))

max_size = len(lines)
forrest = {x + y * 1j: c for y, l in enumerate(lines) for x, c in enumerate(l)}


def is_square_p1(corner: complex, size: int) -> bool:
    return size > 0 and all(
        forrest[p] == "#" for p in (corner + size * x for x in (0, 1, 1j, 1 + 1j))
    )


print(
    "Part 1:",
    sum(
        is_square_p1(p, size)
        for p in forrest
        for size in range(1, max_size - int(max(p.real, p.imag)))
    ),
)


def is_square_p2(corner: complex, size: int) -> int:
    if size == 0:
        return 0

    return sum(
        all(
            forrest[p] == "#"
            for p in (
                corner + x
                for x in (i, size + i * 1j, (size - i) * 1j, (size - i) + size * 1j)
            )
        )
        for i in range(size)
    )


print(
    "Part 2:",
    sum(
        is_square_p2(p, size)
        for p in forrest
        for size in range(1, max_size - int(max(p.real, p.imag)))
    ),
)
