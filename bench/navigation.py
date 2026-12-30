"""A grid planner regression harness. Each cell is one robot footprint."""

import json
import random
from collections import deque
from itertools import product

GRID = set(product(range(15), range(10)))
MAPS = {
    "office": {
        (x, y) for x in (4, 10) for y in range(10) if (x, y) not in ((4, 7), (10, 2))
    },
    "aisles": {(x, y) for x in range(2, 13) for y in (2, 5, 8)},
}


def plan(start, goal, walls):
    q = deque([(start, [])])
    seen = {start}
    while q:
        (x, y), path = q.popleft()
        if (x, y) == goal:
            return path
        for p in ((x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1)):
            if p in GRID and p not in walls and p not in seen:
                seen.add(p)
                q.append((p, path + [p]))
    return []


def run(name, noise, moving, seed):
    rng = random.Random(seed)
    walls = MAPS[name]
    pos, goal = (0, 0), (14, 9)
    known = set()
    blocked = set()
    path = [pos]
    contacts = waits = recoveries = 0
    for tick in range(100):
        if pos == goal:
            break
        obstacle = {(7, abs(tick % 18 - 9))} if moving else set()
        if pos in obstacle:
            contacts += 1
            break
        dx, dy = (
            rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
            if rng.random() < noise
            else (0, 0)
        )
        for x, y in GRID:
            if abs(pos[0] - x) + abs(pos[1] - y) <= 3:
                cell = (x + dx, y + dy)
                if cell in GRID:
                    known.discard(cell)
                    if (x, y) in walls:
                        known.add(cell)
        route = plan(pos, goal, known | blocked | obstacle)
        if not route:
            known.clear()
            waits += 1
            continue
        target = route[0]
        if target in walls:
            blocked.add(target)
            recoveries += 1
            continue
        pos = target
        path.append(pos)
    return dict(
        name=name,
        noise=noise,
        moving=moving,
        seed=seed,
        completed=pos == goal,
        collisions=contacts,
        replans_after_stop=recoveries,
        waits=waits,
        length=len(path) - 1,
        map_error=len((known | blocked) ^ walls) / len(GRID),
        path=path,
    )


if __name__ == "__main__":
    rows = [run(*p) for p in product(MAPS, [0, 0.15, 0.35], [False, True], range(10))]
    for name, walls in MAPS.items():
        assert plan((0, 0), (14, 9), walls)
        assert run(name, 0, False, 0)["completed"]
    with open("navigation.json", "w") as out:
        json.dump(rows, out)
    print(
        len(rows), sum(r["completed"] for r in rows), sum(r["collisions"] for r in rows)
    )
