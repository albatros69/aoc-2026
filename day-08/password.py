#! /usr/bin/env python

import sys

lines = []
for line in sys.stdin:
    lines.append(line.rstrip("\n"))

seed, start, length = "", 0, 0
for l in lines:
    if l.startswith("Seed:"):
        seed = l[6:]
    elif l.startswith("Password start:"):
        start = int(l[15:])
    elif l.startswith("Password length:"):
        length = int(l[16:])


def extend(seed: str, target: int) -> str:

    def rec_ext(result: str, step: int) -> str:
        if len(result) >= target:
            return result

        # print(f"step {step}: {result}")
        return rec_ext(result + result[step - 1 : step - 1 + step][::-1], step + 1)

    return rec_ext(seed, 1)


print("Part 1:", extend(seed, start + length)[start - 1 : start - 1 + length])


def password_p2(offset: int = 0):

    def rec(idx: int) -> str:
        """https://en.wikipedia.org/wiki/Triangular_number"""
        if idx < len(seed):
            return seed[int(idx)]
        curr = idx - len(seed)
        triangular_root = ((8 * curr + 1) ** 0.5 - 1) // 2
        row_start = (triangular_root * (triangular_root + 1)) // 2
        reverse_offset = triangular_root - curr + row_start
        next_val = triangular_root + reverse_offset

        return rec(next_val)

    return "".join((rec(i + offset) for i in range(start - 1, length + start - 1)))


print("Part 1(bis):", password_p2())
print("Part 2:", password_p2(100000000000000))
