"""Fastest maze shortest path: level BFS over a wall-padded byte grid.

Reads the single .in file from MAKEFUN_INPUT_DIR (or /input), which holds
several mazes separated by blank lines, and writes one answer per maze
(shortest S->E length in steps, or -1) to the matching .out file in
MAKEFUN_OUTPUT_DIR (or /output).
"""

import os


def solve_maze(rows):
    width = max(len(r) for r in rows)
    stride = width + 2
    wall_row = b"#" * stride
    parts = [wall_row]
    for r in rows:
        if len(r) < width:
            r = r + b"#" * (width - len(r))
        parts.append(b"#" + r + b"#")
    parts.append(wall_row)
    grid = b"".join(parts)
    start = grid.find(b"S")
    goal = grid.find(b"E")
    if start < 0 or goal < 0:
        return -1
    if start == goal:
        return 0
    # Bidirectional BFS: expand the smaller frontier each level, so open
    # mazes explore roughly half the disc a one-way search would.
    size = len(grid)
    dist_a = [-1] * size
    dist_b = [-1] * size
    dist_a[start] = 0
    dist_b[goal] = 0
    front_a = [start]
    front_b = [goal]
    depth_a = 0
    depth_b = 0
    wall = 35  # '#'
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            depth_a += 1
            nxt = []
            append = nxt.append
            for pos in front_a:
                for nb in (pos - 1, pos + 1, pos - stride, pos + stride):
                    if dist_a[nb] < 0 and grid[nb] != wall:
                        other = dist_b[nb]
                        if other >= 0:
                            return depth_a + other
                        dist_a[nb] = depth_a
                        append(nb)
            front_a = nxt
        else:
            depth_b += 1
            nxt = []
            append = nxt.append
            for pos in front_b:
                for nb in (pos - 1, pos + 1, pos - stride, pos + stride):
                    if dist_b[nb] < 0 and grid[nb] != wall:
                        other = dist_a[nb]
                        if other >= 0:
                            return depth_b + other
                        dist_b[nb] = depth_b
                        append(nb)
            front_b = nxt
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    answers = []
    for name in sorted(names):
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        lines = []
        for block in data.split(b"\n\n"):
            rows = [r.rstrip(b"\r") for r in block.split(b"\n")]
            rows = [r for r in rows if r]
            if rows:
                lines.append(str(solve_maze(rows)))
        answers.append((name[:-3] + ".out", "\n".join(lines) + "\n"))
    os.makedirs(out_dir, exist_ok=True)
    for name, text in answers:
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    main()
