# 64-Maze Blitz Solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/sun-justin/maze64-20261209/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/sun-justin/maze64-20261209/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

[64-Maze Blitz Solver](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) — a fast, exact Python 3.13 solver for batches of up to 64 grid mazes: the minimum 4-directional steps from `S` to `E`, or `-1` when unreachable.

## How it runs

The entry reads the batch from `/input/<id>.in` and writes one answer per maze to `/output/<id>.out`. Standard library only, no network.

## How it is fast

- Each maze is laid out flat in a bytearray padded with a one-cell wall border, so a neighbour is just `idx-1` / `idx+1` / `idx-W` / `idx+W` with no bounds check in the hot loop. Rows are copied with slice assignment and `S`/`E` are found with `bytes.find` — all C speed.
- The search is a bidirectional breadth-first search that expands the smaller frontier one layer at a time. That halves the work on long corridors and finishes almost at once when one end is boxed inside a small walled pocket while the rest of the maze is open.
- Correctness of the two-sided search: a meeting is never trusted on first sight. Every layer is scanned whole, the best meeting total is kept, and the search only stops once twice the shallower frontier depth reaches that best total — in a grid, any shorter path would have its middle node within that reach of both ends. Distances live in plain int lists and frontiers in plain lists: no deque, tuple, dict, set, heap, recursion or numpy anywhere.

## Local check

```
python3 main.py < sample.txt
```

Sample from the bounty (`2` mazes) prints `8` then `-1`. The public practice test (40 mazes, ~212,000 cells) matches its reference output exactly.
