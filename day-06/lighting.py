#! /usr/bin/env python

import sys
from collections import defaultdict
from heapq import heapify, heappop, heappush

lines = []
for line in sys.stdin:
    lines.append(line.rstrip("\n"))

lightings = defaultdict(set)
for l in lines:
    start, _, conns = l.partition("-")
    v = set(conns.split(","))
    lightings[start].update(v)
    for o in v:
        lightings[o].add(start)

size = round(len(lightings) ** 0.5) - 1
corners = [k for k, v in lightings.items() if len(v) == 2]

queue = [(0, c) for c in corners]
seen = {}
heapify(queue)

while queue:
    d, p = heappop(queue)

    if p in seen:  # seen.get(p, size * 2) <= d:
        continue
    seen[p] = d

    if d == size:
        print("Part 1:", p)
        break

    for l in lightings[p]:
        # if seen.get(l, size * 2) > d + 1:
        heappush(queue, (d + 1, l))

origin = corners[0]
coord = {origin: 0}

perimeter = {k for k, v in lightings.items() if len(v) <= 3}


def edge(p):
    e = {origin, p}

    tmp = p
    while tmp not in corners:
        tmp = ((lightings[tmp] & perimeter) - e).pop()
        e.add(tmp)

    return e


abscisses, ordinates = (edge(p) for p in lightings[origin])


try:
    p = origin
    while True:
        new_p = ((lightings[p] & abscisses) - coord.keys()).pop()
        coord[new_p] = coord[p] + 1
        p = new_p
except KeyError:
    pass

new_pts = abscisses
while coord.keys() != lightings.keys():
    tmp = set()
    for p in new_pts:
        new_p = (lightings[p] - coord.keys()).pop()
        coord[new_p] = coord[p] + 1j
        tmp.add(new_p)
    new_pts = tmp


def rotate(c: dict[str, complex]) -> dict[str, complex]:
    return {k: 1j * v for k, v in c.items()}


def flip(c: dict[str, complex]) -> dict[str, complex]:
    return {k: v.conjugate() for k, v in c.items()}


# refs = {"1": (11 + 20j), "2": (10 + 22j), "3": (12 + 20j)}
# result = "7"
refs = {"1": (47 + 30j), "2": (29 + 59j), "3": (56 + 35j)}
result = "2026"


def check(c: dict[str, complex]) -> bool:
    return all(
        c[u] - c[v] == refs[u] - refs[v]
        for u, v in (("1", "2"), ("2", "3"), ("3", "1"))
    )


c = coord
for trans in (lambda x: x, rotate, rotate, rotate, flip, rotate, rotate, rotate):
    c = trans(c)
    if check(c):
        a = c[result] + refs["1"] - c["1"]
        print(
            "Part 2:",
            # *(f"{i}: {c[i]}" for i in ("1", "2", "3", result)),
            # "->",
            # a,
            f"{a.real:.0f},{a.imag:.0f}",
        )
        break
