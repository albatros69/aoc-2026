#! /usr/bin/env python

import sys

lines = []
for line in sys.stdin:
    lines.append(line.rstrip("\n"))


class Room:
    label: str
    rec_grid: dict
    mdn_grid: dict
    size_x: int
    size_y: int
    all_paths: dict[frozenset, int]

    def __init__(self, label: str, grid_rec: list, grid_mdn: list) -> None:
        self.label = label

        self.size_y = len(grid_rec)
        self.size_x = len(grid_rec[0])
        self.rec_grid = {
            x + y * 1j: c for y, l in enumerate(grid_rec) for x, c in enumerate(l)
        }
        self.mdn_grid = {
            x + y * 1j: c for y, l in enumerate(grid_mdn) for x, c in enumerate(l)
        }

        self.empty_spaces = {
            c for c, v in self.mdn_grid.items() if v == "." and self.is_edge(c)
        }
        self.all_paths = {}
        for entry in self.empty_spaces:
            # We cloud trim down this loop (paths are calculated twice), but it's not that costly
            self.all_paths.update(
                {
                    frozenset((entry, out)): d
                    for (out, d) in self.mdn_path(entry)
                    if d > 0
                }
            )

        self.all_dirs = {
            -1: {
                self.entry_to_dir(entry): {
                    -self.entry_to_dir(out): self.all_paths[frozenset((entry, out))] + 1
                    for out in self.empty_spaces
                    if frozenset((entry, out)) in self.all_paths
                }
                for entry in self.empty_spaces
            }
        }

        self.cost = {}

    def __repr__(self) -> str:
        return (
            f'Room "{self.label}":\n'
            + "\n".join(
                "".join(self.rec_grid[x + y * 1j] for x in range(self.size_x))
                for y in range(self.size_y)
            )
            + "\n\n"
            + "\n".join(
                "".join(self.mdn_grid[x + y * 1j] for x in range(self.size_x))
                for y in range(self.size_y)
            )
        )

    def is_edge(self, c: complex) -> bool:
        return c.real in (0, self.size_x - 1) or c.imag in (0, self.size_y - 1)

    def entry_to_dir(self, c) -> complex:
        x, y = (c.real, c.imag)
        if x == 0:
            return 1
        elif y == 0:
            return 1j
        elif x == self.size_x - 1:
            return -1
        elif y == self.size_y - 1:
            return -1j
        else:
            raise ValueError(f"{c} is not an entry")

    def mdn_path(self, entry: complex) -> frozenset:
        queue = [(0, entry)]
        seen = {}
        while queue:
            d, pos = queue.pop()

            if pos in seen and seen[pos] <= d:
                continue
            seen[pos] = d

            for new_pos in (pos + 1, pos - 1, pos + 1j, pos - 1j):
                if self.mdn_grid.get(new_pos, "#") == ".":
                    queue.append((d + 1, new_pos))

        return frozenset((out, seen[out]) for out in self.empty_spaces if out in seen)

    def rec_path(self, entry: complex, level: int):

        queue = [(0, entry, self.entry_to_dir(entry))]
        seen = {}
        while queue:
            d, pos, entry_dir = queue.pop()

            if pos not in self.rec_grid:
                continue

            if (pos, entry_dir) in seen and seen[(pos, entry_dir)] <= d:
                continue
            seen[(pos, entry_dir)] = d

            for new_dir, cost in (
                ROOMS[self.rec_grid[pos]].exit_dirs(level - 1, entry_dir).items()
            ):
                queue.append((d + cost, pos + new_dir, new_dir))

        return [(pos, dir, d) for (pos, dir), d in seen.items() if self.is_edge(pos)]

    def exit_dirs(self, level, entry_dir):
        return self.all_dirs[level].get(entry_dir, {})

    def compute_level(self, level):

        self.all_dirs.setdefault(level, {})
        for entry in (
            self.size_y // 2 * 1j,
            self.size_x // 2,
            self.size_x - 1 + self.size_y // 2 * 1j,
            self.size_x // 2 + (self.size_y - 1) * 1j,
        ):
            self.all_dirs[level] |= {
                self.entry_to_dir(entry): {
                    out_dir: (
                        d + ROOMS[self.rec_grid[pos]].exit_dirs(level - 1, dir)[out_dir]
                    )
                    for pos, dir, d in self.rec_path(entry, level)
                    if entry != pos
                    and (out_dir := -self.entry_to_dir(pos))
                    in ROOMS[self.rec_grid[pos]].exit_dirs(level - 1, dir)
                }
            }


in_room, in_grid = False, False
label, grid_rec, grid_mdn = "", [], []
ROOMS = {}
for l in lines:
    if l:
        if l.startswith("Room"):
            in_room = True
            label = l[6]
            grid_rec, grid_mdn = [], []
        elif l.startswith(".") or l.startswith("#"):
            grid_mdn.append(l)
        else:
            grid_rec.append(l)

    if in_room and in_grid:
        in_grid = bool(l)
    elif in_room and not in_grid:
        if not l and grid_mdn:
            in_room = False
            ROOMS[label] = Room(label, grid_rec, grid_mdn)
            label, grid_rec, grid_mdn = "", [], []

if label and grid_mdn:
    ROOMS[label] = Room(label, grid_rec, grid_mdn)

for level in range(0, 9):
    # Level -1 is the mundane
    for r in ROOMS.values():
        r.compute_level(level)

print("Part 1:", ROOMS["T"].all_dirs[level][1][1] - 1)
