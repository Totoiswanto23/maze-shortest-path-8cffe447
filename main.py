"""Fastest maze shortest-path solver (program/v1 harness).

Reads the single .in file in MAKEFUN_INPUT_DIR (fallback /input): one or
more grid mazes separated by one empty line, cells '#', '.', 'S', 'E'.
Writes one answer per maze to the matching .out file in
MAKEFUN_OUTPUT_DIR (fallback /output): the fewest 4-directional moves
from S to E, or -1 when E is unreachable.
"""
import os


def solve(chunk):
    """Shortest S->E move count for one maze given as raw bytes.

    Bidirectional breadth-first search, one whole level at a time,
    always expanding the smaller frontier (ties go to the shallower
    side, so a plain corridor is searched from both ends).  Cells
    claimed from S are marked 0 and from E are marked 1 in the grid
    itself; '.' (46) is the only still-open byte, so walls, newlines
    and claimed cells all fail the same single comparison.  A parallel
    list records each claimed cell's distance from its own end, which
    prices a meeting exactly even when the two sides have expanded an
    unequal number of levels.  Any path not yet found is longer than
    da + db (otherwise its cells would already be claimed from both
    ends), so a meeting priced at da + db + 1 is optimal on the spot
    and the search stops as soon as da + db + 1 reaches the best
    meeting price seen.
    """
    nl = chunk.find(b"\n")
    width = len(chunk) if nl < 0 else nl
    stride = width + 1
    s_pos = chunk.find(b"S")
    e_pos = chunk.find(b"E")
    sr, sc = divmod(s_pos, stride)
    er, ec = divmod(e_pos, stride)
    manhattan = abs(sr - er) + abs(sc - ec)
    walls = chunk.count(b"#")
    if walls == 0:
        # No walls at all: the answer is the Manhattan distance.
        return manhattan
    # Pad with a wall row above and below; the newline at each row end is
    # itself a non-open byte, so left/right moves off a row land on it and
    # no bounds checks are needed inside the search.
    grid = bytearray(b"#" * stride + chunk + b"\n" + b"#" * stride)
    start = s_pos + stride
    goal = e_pos + stride
    if manhattan >= 24 and walls * 4 <= len(chunk):
        # Open or sparse maze: a path that only steps toward E (never
        # increasing the Manhattan distance) has exactly `manhattan`
        # moves, the least possible, so finding one settles the maze
        # without a full search.  Depth-first over the two toward-E
        # directions only, on a copy of the grid, with a step budget so
        # a maze with no such path falls through to the search below
        # having spent only a bounded amount of work.
        probe = bytearray(grid)
        vstep = stride if er > sr else -stride if er < sr else 0
        hstep = 1 if ec > sc else -1 if ec < sc else 0
        steps = [vstep, hstep] if abs(er - sr) >= abs(ec - sc) else [hstep, vstep]
        steps = [s for s in steps if s]
        probe[start] = 0
        stack = [start]
        budget = 6 * manhattan + 2048
        visited = 0
        while stack:
            cell = stack.pop()
            visited += 1
            if visited > budget:
                break
            for st in steps:
                nb = cell + st
                if nb == goal:
                    return manhattan
                if probe[nb] == 46:
                    probe[nb] = 0
                    stack.append(nb)
    grid[start] = 0
    grid[goal] = 1
    dist = [0] * len(grid)
    fa = [start]
    fb = [goal]
    da = db = 0
    best = 1 << 30
    while fa and fb:
        if da + db + 1 >= best:
            break
        if len(fa) < len(fb) or (len(fa) == len(fb) and da <= db):
            nd = da + 1
            floor = da + db + 1
            nxt = []
            append = nxt.append
            for cell in fa:
                nb = cell - stride
                v = grid[nb]
                if v == 46:
                    grid[nb] = 0
                    dist[nb] = nd
                    append(nb)
                elif v == 1:
                    cand = nd + dist[nb]
                    if cand < best:
                        if cand == floor:
                            return cand
                        best = cand
                nb = cell + stride
                v = grid[nb]
                if v == 46:
                    grid[nb] = 0
                    dist[nb] = nd
                    append(nb)
                elif v == 1:
                    cand = nd + dist[nb]
                    if cand < best:
                        if cand == floor:
                            return cand
                        best = cand
                nb = cell - 1
                v = grid[nb]
                if v == 46:
                    grid[nb] = 0
                    dist[nb] = nd
                    append(nb)
                elif v == 1:
                    cand = nd + dist[nb]
                    if cand < best:
                        if cand == floor:
                            return cand
                        best = cand
                nb = cell + 1
                v = grid[nb]
                if v == 46:
                    grid[nb] = 0
                    dist[nb] = nd
                    append(nb)
                elif v == 1:
                    cand = nd + dist[nb]
                    if cand < best:
                        if cand == floor:
                            return cand
                        best = cand
            fa = nxt
            da = nd
        else:
            nd = db + 1
            floor = da + db + 1
            nxt = []
            append = nxt.append
            for cell in fb:
                nb = cell - stride
                v = grid[nb]
                if v == 46:
                    grid[nb] = 1
                    dist[nb] = nd
                    append(nb)
                elif v == 0:
                    cand = nd + dist[nb]
                    if cand < best:
                        if cand == floor:
                            return cand
                        best = cand
                nb = cell + stride
                v = grid[nb]
                if v == 46:
                    grid[nb] = 1
                    dist[nb] = nd
                    append(nb)
                elif v == 0:
                    cand = nd + dist[nb]
                    if cand < best:
                        if cand == floor:
                            return cand
                        best = cand
                nb = cell - 1
                v = grid[nb]
                if v == 46:
                    grid[nb] = 1
                    dist[nb] = nd
                    append(nb)
                elif v == 0:
                    cand = nd + dist[nb]
                    if cand < best:
                        if cand == floor:
                            return cand
                        best = cand
                nb = cell + 1
                v = grid[nb]
                if v == 46:
                    grid[nb] = 1
                    dist[nb] = nd
                    append(nb)
                elif v == 0:
                    cand = nd + dist[nb]
                    if cand < best:
                        if cand == floor:
                            return cand
                        best = cand
            fb = nxt
            db = nd
    return best if best < (1 << 30) else -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = [n for n in os.listdir(in_dir) if n.endswith(".in")][0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    if data.endswith(b"\n"):
        data = data[:-1]
    answers = [str(solve(chunk)) for chunk in data.split(b"\n\n")]
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(answers) + "\n")


main()
