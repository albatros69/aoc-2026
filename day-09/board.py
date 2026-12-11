#! /usr/bin/env python

import sys
from collections import defaultdict
from functools import cache
from time import sleep

lines = []
for line in sys.stdin:
    lines.append(line.rstrip("\n"))
max_y = len(lines)
max_x = len(lines[0])

board = defaultdict(lambda: "#")
board.update({x + y * 1j: c for y, l in enumerate(lines) for x, c in enumerate(l)})


def to_fix(b: dict[complex, str], c: complex) -> bool:
    return b[c] == "." and sum(b[c + v] == "." for v in (-1j, 1, 1j, -1)) <= 2


possibles = {
    "|": ({"|", "F", "7"}, {"#", "|", "F", "L"}, {"|", "L", "J"}, {"#", "|", "J", "7"}),
    "-": ({"#", "-", "L", "J"}, {"-", "J", "7"}, {"#", "-", "F", "7"}, {"-", "F", "L"}),
    "F": ({"#", "-", "L", "J"}, {"-", "J", "7"}, {"|", "L", "J"}, {"#", "|", "J", "7"}),
    "7": ({"#", "-", "L", "J"}, {"#", "|", "F", "L"}, {"|", "L", "J"}, {"-", "F", "L"}),
    "L": ({"|", "F", "7"}, {"-", "J", "7"}, {"#", "-", "F", "7"}, {"#", "|", "J", "7"}),
    "J": ({"|", "F", "7"}, {"#", "|", "F", "L"}, {"#", "-", "F", "7"}, {"-", "F", "L"}),
}


def compatible(b, c) -> set[str]:
    neigh_vals = tuple(b[c + v] for v in (-1j, 1, 1j, -1))
    return {
        k
        for k, v in possibles.items()
        if all(x in s or x == "." for (x, s) in zip(neigh_vals, v))
    }


def fix(b, c):
    result = compatible(b, c)
    if len(result) == 1:
        return result.pop()

    return "."


def fix_board(board: dict[complex, str]) -> dict[complex, str]:
    b = board.copy()
    work = {c for c in board if to_fix(b, c)}
    while work:
        # print_board(b, work)
        b.update({c: fix(b, c) for c in work})
        # print_board(b)

        if all(b[c] == "." for c in work):
            break

        work = {c for c in b if to_fix(b, c)}

    return b


def print_board(b, work=set()):
    print(
        "\n".join(
            "".join("@" if x + y * 1j in work else b[x + y * 1j] for x in range(max_x))
            for y in range(max_y)
        )
        .replace("F", "┌")
        .replace("7", "┐")
        .replace("L", "└")
        .replace("J", "┘")
        .replace("-", "─")
        .replace("|", "│")
        .replace("#", "▮")
    )


tmp = fix_board(board)
print_board(tmp)

times = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13, "#": 0, ".": 0}


def print_time(b):
    return sum(
        times[b[x + y * 1j]] * (1 + 1000 * x + y)
        for y in range(max_y)
        for x in range(max_x)
    )


print("Part 1:", print_time(tmp))


next_neighs = {
    "|": (-1j, 1j),
    "-": (-1, 1),
    "F": (1, 1j),
    "7": (-1, 1j),
    "L": (1, -1j),
    "J": (-1, -1j),
    "#": (),
    ".": (0,),
}


def forward(b: dict[complex, str], pos: complex) -> tuple:
    new_pos = tuple(pos + i for i in next_neighs[b[pos]])
    paths = (frozenset((pos,)), frozenset((pos,)))

    # print("fwd", pos, b[pos], new_pos)
    while any(b[x] != "." for x in new_pos):
        old_pos = new_pos
        paths = tuple(p | {c} for p, c in zip(paths, new_pos))
        new_pos = tuple(
            (
                tuple(
                    new_pos[j] + i
                    for i in next_neighs[b[new_pos[j]]]
                    if new_pos[j] + i not in paths[j]
                )
                or (new_pos[j],)
            )[0]
            for j in (0, 1)
        )
        if old_pos == new_pos:
            break

    result = new_pos, tuple(p - {c} for p, c in zip(paths, new_pos))
    # print("fwd", pos, b[pos], "->", result)
    return result


# print_board(tmp, {2 + 5j, (1 + 4j), (2 + 4j)})
# print(forward(tmp, 2 + 5j))
# exit()

all_tiles = set(c for c, v in board.items() if v != "#")
queue = [(0, tmp.copy(), frozenset())]
final_time = 0
final_board = None

while queue:
    pos, b, path = queue.pop()
    # print(pos, b[pos])
    # print_board(b, path)
    # sleep(1)

    if pos in path:
        if (
            pos == 0
            and set(c for c, v in b.items() if v not in ("#", ".")) == all_tiles
        ):
            final_board = b
            final_time = print_time(b)
            break
        continue

    if b[pos] == "#" or b[pos] not in compatible(b, pos) | {"."}:
        continue

    if b[pos] == ".":
        queue.extend((pos, b | {pos: new_val}, path) for new_val in compatible(b, pos))
    else:
        for n in next_neighs[b[pos]]:
            new_pos = pos + n
            if b[new_pos] == "#":
                continue
            if new_pos == 0 or new_pos not in path:
                queue.append((new_pos, b | {}, path | {pos}))
        # for n, p in zip(*forward(b, pos)):
        #     if n == 0 or n not in path:
        #         queue.append((n, b | {}, path | p))
    print(len(queue), " " * 10, end="\r")
    # if len(queue) >= 1000:
    #     break

# print("\n".join(f"{pos}: {path}" for pos, _, path in queue))
print("Part 2:", final_time)
print_board(final_board)
