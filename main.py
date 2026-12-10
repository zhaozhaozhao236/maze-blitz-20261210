"""Fewest-steps maze solver for a batch of mazes.

Reads the single batch file in /input (T, then per maze "R C" and R rows
of '.', '#', 'S', 'E') and writes one answer per maze to /output/<id>.out:
the fewest 4-directional steps from S to E, or -1 if unreachable.

Each maze becomes one flat bytearray padded with a wall border, so a step
is a single index offset (+-1, +-width) with no bounds checks and no row
wrap-around.  Bidirectional breadth-first search expands the smaller
frontier layer by layer, marking visited cells in place, and stops the
moment the two searches meet.  With two path arguments it reads/writes
those instead, for local testing.
"""

import os
import sys

WALL = 35  # '#'
START = 83  # 'S'
EXIT = 69  # 'E'
FROM_START = 1
FROM_GOAL = 2


def solve_maze(rows, cols):
    width = cols + 2
    grid = bytearray(b"#" * width)
    for row in rows:
        grid += b"#"
        grid += row
        grid += b"#"
    grid += b"#" * width
    start = grid.index(START)
    goal = grid.index(EXIT)
    if start == goal:
        return 0
    # Bidirectional BFS: expand whichever frontier is smaller.  Cells are
    # marked in place (FROM_START / FROM_GOAL, distinct from WALL);
    # meeting the other side's mark closes a shortest path.
    grid[start] = FROM_START
    grid[goal] = FROM_GOAL
    front_a, front_b = [start], [goal]
    depth_a = depth_b = 0
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            depth_a += 1
            nxt_front = []
            for cell in front_a:
                for nxt in (cell - 1, cell + 1, cell - width, cell + width):
                    mark = grid[nxt]
                    if mark == FROM_GOAL:
                        return depth_a + depth_b
                    if mark != WALL and mark != FROM_START:
                        grid[nxt] = FROM_START
                        nxt_front.append(nxt)
            front_a = nxt_front
        else:
            depth_b += 1
            nxt_front = []
            for cell in front_b:
                for nxt in (cell - 1, cell + 1, cell - width, cell + width):
                    mark = grid[nxt]
                    if mark == FROM_START:
                        return depth_a + depth_b
                    if mark != WALL and mark != FROM_GOAL:
                        grid[nxt] = FROM_GOAL
                        nxt_front.append(nxt)
            front_b = nxt_front
    return -1


def solve(data):
    lines = data.split(b"\n")
    answers = []
    pos = 1
    for _ in range(int(lines[0])):
        rows_count, cols = map(int, lines[pos].split())
        pos += 1
        answers.append(solve_maze(lines[pos:pos + rows_count], cols))
        pos += rows_count
    return answers


def main():
    if len(sys.argv) > 2:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        name = os.listdir("/input")[0]
        in_path = os.path.join("/input", name)
        out_path = os.path.join(
            "/output", name[:-3] + ".out" if name.endswith(".in") else name + ".out")
    with open(in_path, "rb") as fh:
        answers = solve(fh.read())
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w") as fh:
        fh.write("\n".join(map(str, answers)) + ("\n" if answers else ""))
    os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
