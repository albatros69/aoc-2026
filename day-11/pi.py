#! /usr/bin/env python

import sys

from asteval import Interpreter

lines = []
for line in sys.stdin:
    lines.append(line.rstrip("\n"))


aeval = Interpreter()


def txt2lbd(expr: str):

    tmp = expr[6:]
    if " if " in tmp:
        tmp += " else acc"

    def f(acc: int) -> int:
        return aeval(tmp.replace("acc", f"{acc}"))

    return f


result = 2026
for f in (txt2lbd(l) for l in lines):
    result = f(result)
print("Part 1:", result)


def rev_txt2lbd(expr: str):

    tmp = expr[6:].split()

    def compress(ranges):
        if len(ranges) < 2:
            return ranges
        r1, r2, *tail = ranges
        if r1.stop >= r2.start:
            return compress([range(r1.start, r2.stop)] + tail)
        return [r1] + compress([r2] + tail)

    def f(ranges) -> list:
        if tmp[1] == "+":
            rev = [
                range(acc.start - int(tmp[2]), acc.stop - int(tmp[2])) for acc in ranges
            ]
        else:
            rev = [
                range(int(tmp[0]) - acc.stop + 1, int(tmp[0]) - acc.start + 1)
                for acc in ranges
            ]

        if len(tmp) == 3:
            return rev

        pivot = int(tmp[6]) + (tmp[5] == ">")
        L, R = (ranges, rev) if tmp[5] == ">" else (rev, ranges)

        M = [range(r.start, pivot) for r in L if r.start <= pivot < r.stop] + [
            range(pivot, r.stop) for r in R if r.start <= pivot < r.stop
        ]
        L = sorted((r for r in L if r.stop <= pivot), key=lambda r: (r.start, r.stop))
        R = sorted((r for r in R if r.start >= pivot), key=lambda r: (r.start, r.stop))

        return L[:-1] + compress(L[-1:] + M + R[:1]) + R[1:]

    return f


result = [range(2026, 2027)]
for f in (rev_txt2lbd(l) for l in lines[::-1]):
    result = f(result)

print("Part 2:", sum(len(r) for r in result))
