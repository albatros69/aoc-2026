#! /usr/bin/env python

import sys
from collections import Counter
from functools import cache
from itertools import pairwise

lines = []
for line in sys.stdin:
    lines.append(line.rstrip("\n"))

waypoints = "roygbv"
W = waypoints * 2


@cache
def distance(start: str, end: str) -> int:
    return W[W.index(start) + 1 :].index(end) + 1


for program in lines:
    print("Part 1:", sum(distance(s, e) for (s, e) in pairwise("r" + program)))

for program in lines:
    # p = "".join(sorted(program, key=lambda x: distance("r", x), reverse=True))
    # print("Part 2:", sum(distance(s, e) for (s, e) in pairwise("r" + p)))
    cpt = Counter(program)
    p = "".join(c * cpt[c] for c in "r" + waypoints[:0:-1])
    print("Part 2:", sum(distance(s, e) for (s, e) in pairwise("r" + p)))
