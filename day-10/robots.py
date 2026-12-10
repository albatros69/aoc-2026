#! /usr/bin/env python

import sys
from heapq import heappop, heappush
from math import prod

lines = []
for line in sys.stdin:
    lines.append(line.rstrip("\n"))


class Region:
    size_x: int
    size_y: int
    grid: dict
    robots: tuple
    shelters: set

    def __init__(self, text) -> None:
        self.size_y = len(text)
        self.size_x = len(text[0])

        self.grid = {x + y * 1j: c for y, l in enumerate(text) for x, c in enumerate(l)}

        self.robots = tuple(p for p in self.grid if self.grid[p] == "@")
        self.grid.update({p: "." for p in self.robots})
        self.shelters = set(p for p in self.grid if self.grid[p] == "S")
        self.grid.update({p: "." for p in self.shelters})

    def __repr__(self) -> str:
        return "\n".join(
            "".join(self.grid[x + y * 1j] for x in range(self.size_x))
            for y in range(self.size_y)
        )

    def repr_path(self, path):
        return "\n".join(
            "".join(
                "x" if x + y * 1j in path else self.grid[x + y * 1j]
                for x in range(self.size_x)
            )
            for y in range(self.size_y)
        )

    def path_robot(self, robot) -> int:
        class Item:
            pos: complex
            path: list
            dist: int

            def __init__(self, pos, path, dist) -> None:
                self.pos = pos
                self.path = path
                self.dist = dist

            def __lt__(self, other):
                return self.dist < other.dist

            def __repr__(self) -> str:
                return f"{self.pos}, {self.dist}: {self.path}"

        queue = [Item(robot, [], 0)]
        while queue:
            item = heappop(queue)

            if item.pos in self.shelters:
                return item.dist

            if item.pos in item.path:
                continue

            for n in (1, -1, 1j, -1j):
                new_pos = item.pos + n
                if self.grid[new_pos] in "." and (
                    not item.path or new_pos != item.path[-1]
                ):
                    heappush(
                        queue, Item(new_pos, item.path + [item.pos], item.dist + 1)
                    )

        raise ValueError

    def path_robots(self) -> int:
        all_dists = {p: self.path_robot(p) for p in self.grid if self.grid[p] == "."}

        class Item:
            pos: tuple[complex]
            dist: int

            def __init__(self, pos, dist) -> None:
                self.pos = pos
                self.dist = dist
                self.cmp = self.dist + max(all_dists[p] for p in self.pos)

            def __lt__(self, other):
                return self.cmp < other.cmp

            def __repr__(self) -> str:
                return f"{self.pos}, {self.dist}"

        queue = [Item(self.robots, 0)]
        seen = set()
        while queue:
            item = heappop(queue)
            # print(len(queue), end="\r")

            if set(item.pos) == self.shelters:
                # print(item.dist, " " * 10)
                return item.dist

            if item.pos in seen:
                continue

            seen.add(item.pos)

            for n in (1, -1, 1j, -1j):
                new_pos = tuple(
                    p + n if self.grid[p + n] == "." else p for p in item.pos
                )
                if new_pos not in seen:
                    heappush(queue, Item(new_pos, item.dist + 1))

        raise ValueError

    def count_instructions(self):
        return sum(self.path_robot(r) for r in self.robots)


regions = []
current_region, y = [], 0
for l in lines:
    if l:
        current_region.append(l)
        y += 1
    else:
        regions.append(Region(current_region))
        current_region, y = [], 0

if current_region:
    regions.append(Region(current_region))

# print("\n------\n".join(f"{r}" for r in regions))


print("Part 1:", prod(r.count_instructions() for r in regions))
print("Part 2:", prod(r.path_robots() for r in regions))
