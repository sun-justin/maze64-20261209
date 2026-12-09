# SPDX-License-Identifier: MIT
"""64-Maze Blitz: fastest exact shortest-path solver for batches of grid mazes.

Reads the single batch file from /input/<id>.in and writes one answer per
maze to /output/<id>.out: the minimum number of 4-directional steps from
'S' to 'E', or -1 when 'E' cannot be reached.  Python 3.13, stdlib only.

Speed design
------------
* The whole input is read once as bytes and split in C.
* Each maze is laid out flat in a bytearray padded with a one-cell wall
  border, so a neighbour is just idx-1 / idx+1 / idx-W / idx+W and no
  bounds check is ever needed in the hot loop; rows are copied with
  slice assignment and 'S'/'E' are found with bytes.find (both C speed).
* Search is a bidirectional breadth-first search, expanding the smaller
  frontier one layer at a time.  That halves the work on long corridors
  and finishes almost at once when one end is boxed inside a small
  walled pocket while the rest of the maze is open: the pocket side
  exhausts after a few cells instead of flooding the whole open area.
* Correctness of the two-sided search: a meeting is never trusted on
  first sight.  Every layer is scanned whole and the best meeting total
  seen so far is kept; the search only stops once twice the shallower
  frontier depth reaches that best total.  That bound is exact: in a
  grid, any meeting total has the same parity as the true shortest
  length, so a shorter path than the best would have its middle node
  within ceil(best / 2) steps of both ends, and such a node is met by
  both searches before the stop condition can fire.  A first-meeting
  shortcut would be wrong here: the two sides can reach different
  depths, so the first meeting found need not be the shortest path.
* Distances live in two plain int lists (fastest indexing in CPython);
  the frontiers are plain lists used as queues, so no deque, tuple,
  dict, set, heap or recursion appears anywhere.
"""

import os
import sys

WALL = 35  # ord('#')
INF = 1 << 30


def solve_batch(data):
    """Solve every maze in one input batch given as bytes; return answers."""
    lines = data.splitlines()
    n = len(lines)
    pos = 0
    # First line: T.  Skip any stray blank lines defensively (spec: none).
    while pos < n and not lines[pos]:
        pos += 1
    total = int(lines[pos])
    pos += 1
    out = []
    append = out.append

    for _ in range(total):
        while pos < n and not lines[pos]:
            pos += 1
        r_c = lines[pos].split()
        pos += 1
        rows = int(r_c[0])
        cols = int(r_c[1])
        width = cols + 2
        # Flat grid padded with walls: '#' everywhere, rows copied in.
        grid = bytearray(b'#' * ((rows + 2) * width))
        start = -1
        goal = -1
        base = width + 1
        for r in range(rows):
            row = lines[pos]
            pos += 1
            off = base + r * width
            grid[off:off + cols] = row
            s = row.find(b'S')
            if s >= 0:
                start = off + s
            e = row.find(b'E')
            if e >= 0:
                goal = off + e

        # Bidirectional BFS, layer by layer, smaller frontier first.
        size = (rows + 2) * width
        dist_a = [-1] * size
        dist_b = [-1] * size
        dist_a[start] = 0
        dist_b[goal] = 0
        front_a = [start]
        front_b = [goal]
        depth_a = 0
        depth_b = 0
        best = INF
        w = width
        g = bytes(grid)

        while front_a and front_b:
            if best != INF:
                shallow = depth_a if depth_a < depth_b else depth_b
                if 2 * shallow >= best:
                    break
            if len(front_a) <= len(front_b):
                cur_front, cur_dist, other_dist = front_a, dist_a, dist_b
                depth_a += 1
                nxt = []
                for cell in cur_front:
                    d = depth_a
                    nb = cell - 1
                    if g[nb] != WALL and cur_dist[nb] < 0:
                        od = other_dist[nb]
                        if od >= 0:
                            if d + od < best:
                                best = d + od
                        else:
                            cur_dist[nb] = d
                            nxt.append(nb)
                    nb = cell + 1
                    if g[nb] != WALL and cur_dist[nb] < 0:
                        od = other_dist[nb]
                        if od >= 0:
                            if d + od < best:
                                best = d + od
                        else:
                            cur_dist[nb] = d
                            nxt.append(nb)
                    nb = cell - w
                    if g[nb] != WALL and cur_dist[nb] < 0:
                        od = other_dist[nb]
                        if od >= 0:
                            if d + od < best:
                                best = d + od
                        else:
                            cur_dist[nb] = d
                            nxt.append(nb)
                    nb = cell + w
                    if g[nb] != WALL and cur_dist[nb] < 0:
                        od = other_dist[nb]
                        if od >= 0:
                            if d + od < best:
                                best = d + od
                        else:
                            cur_dist[nb] = d
                            nxt.append(nb)
                front_a = nxt
            else:
                cur_front, cur_dist, other_dist = front_b, dist_b, dist_a
                depth_b += 1
                nxt = []
                for cell in cur_front:
                    d = depth_b
                    nb = cell - 1
                    if g[nb] != WALL and cur_dist[nb] < 0:
                        od = other_dist[nb]
                        if od >= 0:
                            if d + od < best:
                                best = d + od
                        else:
                            cur_dist[nb] = d
                            nxt.append(nb)
                    nb = cell + 1
                    if g[nb] != WALL and cur_dist[nb] < 0:
                        od = other_dist[nb]
                        if od >= 0:
                            if d + od < best:
                                best = d + od
                        else:
                            cur_dist[nb] = d
                            nxt.append(nb)
                    nb = cell - w
                    if g[nb] != WALL and cur_dist[nb] < 0:
                        od = other_dist[nb]
                        if od >= 0:
                            if d + od < best:
                                best = d + od
                        else:
                            cur_dist[nb] = d
                            nxt.append(nb)
                    nb = cell + w
                    if g[nb] != WALL and cur_dist[nb] < 0:
                        od = other_dist[nb]
                        if od >= 0:
                            if d + od < best:
                                best = d + od
                        else:
                            cur_dist[nb] = d
                            nxt.append(nb)
                front_b = nxt
        append(-1 if best == INF else best)
    return out


def main():
    in_dir = '/input'
    try:
        names = [name for name in os.listdir(in_dir) if name.endswith('.in')]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        case_id = name[:-3]
        with open(os.path.join(in_dir, name), 'rb') as fh:
            data = fh.read()
        answers = solve_batch(data)
        os.makedirs('/output', exist_ok=True)
        with open(os.path.join('/output', case_id + '.out'), 'wb') as fh:
            fh.write('\n'.join(str(a) for a in answers).encode() + b'\n')
    else:
        # Local fallback (sample check): stdin in, stdout out.
        data = sys.stdin.buffer.read()
        if data:
            answers = solve_batch(data)
            sys.stdout.write('\n'.join(str(a) for a in answers) + '\n')


if __name__ == '__main__':
    main()
