#! /usr/bin/env python

import sys
from collections import Counter
from math import prod

lines = []
for line in sys.stdin:
    lines.append(line.rstrip("\n"))

crate_ids = Counter(int(l) for l in lines)

print("Part 1:", prod((a for a, _ in crate_ids.most_common(3))))
print("Part 2:", prod((a for a, _ in crate_ids.most_common()[-3:])))
