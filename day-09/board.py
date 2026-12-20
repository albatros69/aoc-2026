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
# print_board(tmp)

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


# print_board(tmp, {2 + 5j, (1 + 4j), (2 + 4j)})
# print(forward(tmp, 2 + 5j))
# exit()

all_tiles = set(c for c, v in board.items() if v != "#")
total = len(all_tiles)


def settle(b, cells):
    """Propage autour de `cells` (dont la valeur vient de changer).
    b doit être une copie privée (modifiée en place).
    Renvoie b, ou None en cas de contradiction."""
    work = list(cells)
    while work:
        c = work.pop()
        for v in (-1j, 1, 1j, -1):
            n = c + v
            val = b[n]
            if val == "#":
                continue
            comp = compatible(b, n)
            if val == ".":
                if not comp:
                    return None
                if len(comp) == 1:
                    b[n] = next(iter(comp))
                    work.append(n)
            elif val not in comp:
                return None
    return b


def reachable_ok(b, pos, path):
    seen = {pos}
    stack = [pos]
    while stack:
        c = stack.pop()
        for d in (-1j, 1, 1j, -1):
            n = c + d
            if n in seen or n in path or b[n] == "#":
                continue
            # arête c-n possible : chaque côté est soit indécis, soit connecté vers l'autre
            if (b[c] == "." or d in next_neighs[b[c]]) and (
                b[n] == "." or -d in next_neighs[b[n]]
            ):
                seen.add(n)
                stack.append(n)
    return len(seen) == total - len(path)  # pos compris


final_board = None
final_time = 0
queue = [(1, tmp, frozenset({0}))]

while queue:
    pos, b, path = queue.pop()

    if b[pos] == "#" or b[pos] not in compatible(b, pos) | {"."}:
        continue

    if b[pos] == ".":
        cands = compatible(b, pos)
        for new_val in cands:
            nb = settle(b | {pos: new_val}, (pos,))
            if nb is not None and (len(cands) == 1 or reachable_ok(nb, pos, path)):
                queue.append((pos, nb, path))
        continue

    for n in next_neighs[b[pos]]:
        new_pos = pos + n
        if b[new_pos] == "#":
            continue
        if new_pos == 0:
            if len(path) + 1 == total:  # boucle complète
                final_board = b
                final_time = print_time(final_board)
                break
        elif new_pos not in path:
            queue.append((new_pos, b, path | {pos}))

print("Part 2:", final_time)
# print_board(final_board)
