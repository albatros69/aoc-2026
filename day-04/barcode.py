#! /usr/bin/env python

import sys

lines = []
for line in sys.stdin:
    lines.append(line.rstrip("\n"))


def match(s: str, cmp: str) -> bool:
    return all((a == b or a == "?" or b == "?") for (a, b) in zip(s, cmp))


def merge(s1: str, s2: str) -> str:
    if not match(s1, s2):
        raise ValueError
    if len(s1) > len(s2):
        return s1
    return "".join(a if b == "?" else b for (a, b) in zip(s1, s2))


def compact(barcode: str) -> str:

    result = ""
    for c in barcode:
        result += c

        try:
            tmp = result
            for j in range(0, len(barcode), len(result)):
                tmp = merge(tmp, barcode[j : j + len(tmp)])
        except ValueError:
            continue
        else:
            return tmp

    return barcode


print("Part 1:", sum(len(compact(l)) for l in lines))
print("Part 2:", len(compact("".join(lines))))
