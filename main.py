#!/usr/bin/env python3
"""Nonogram Rescue solver: exact line DP propagation + branching.
Input stdin: R C, R row clues, C column clues, R given-cell lines (# . ?).
Output: R lines of # and .
"""
import sys
sys.setrecursionlimit(10000)

def line_possible(n, runs, known):
    """Return list of sets: possible values (0/1) per cell, or None if impossible.
    DP over (pos, run_index, current_run_length)."""
    runs = [r for r in runs if r > 0]
    # state: (j, k) j runs completed/started index, k = length of current open run (0 = between runs)
    from functools import lru_cache
    # forward reachable per position
    fwd = [set() for _ in range(n + 1)]
    fwd[0].add((0, 0))
    def transitions(state, val):
        j, k = state
        if val == 1:
            if j < len(runs) and k < runs[j]:
                yield (j, k + 1)
        else:
            if k == 0:
                yield (j, 0)
            elif j < len(runs) and k == runs[j]:
                yield (j + 1, 0)
    for i in range(n):
        for st in fwd[i]:
            for val in (0, 1):
                if known[i] != -1 and known[i] != val: continue
                for ns in transitions(st, val):
                    fwd[i + 1].add(ns)
    accept = {(len(runs), 0)}
    if runs and (len(runs) - 1, runs[-1]) in fwd[n]:
        accept.add((len(runs) - 1, runs[-1]))
    if not (fwd[n] & accept):
        return None
    # backward: states at i that can reach accept
    bwd = [set() for _ in range(n + 1)]
    bwd[n] = fwd[n] & accept
    possible = [set() for _ in range(n)]
    for i in range(n - 1, -1, -1):
        for st in fwd[i]:
            for val in (0, 1):
                if known[i] != -1 and known[i] != val: continue
                for ns in transitions(st, val):
                    if ns in bwd[i + 1]:
                        bwd[i].add(st); possible[i].add(val)
    return possible

def propagate(grid, row_clues, col_clues):
    R = len(grid); C = len(grid[0]) if R else 0
    changed = True
    while changed:
        changed = False
        for r in range(R):
            p = line_possible(C, row_clues[r], grid[r])
            if p is None: return None
            for c in range(C):
                if grid[r][c] == -1 and len(p[c]) == 1:
                    grid[r][c] = next(iter(p[c])); changed = True
        for c in range(C):
            col = [grid[r][c] for r in range(R)]
            p = line_possible(R, col_clues[c], col)
            if p is None: return None
            for r in range(R):
                if grid[r][c] == -1 and len(p[r]) == 1:
                    grid[r][c] = next(iter(p[r])); changed = True
    return grid

def solve(grid, row_clues, col_clues):
    grid = propagate([row[:] for row in grid], row_clues, col_clues)
    if grid is None: return None
    R = len(grid); C = len(grid[0]) if R else 0
    unknown = [(r, c) for r in range(R) for c in range(C) if grid[r][c] == -1]
    if not unknown: return grid
    # branch on unknown cell in the row+column with fewest unknowns
    def score(rc):
        r, c = rc
        return sum(1 for x in grid[r] if x == -1) + sum(1 for rr in range(R) if grid[rr][c] == -1)
    r, c = min(unknown, key=score)
    for val in (1, 0):
        trial = [row[:] for row in grid]; trial[r][c] = val
        res = solve(trial, row_clues, col_clues)
        if res is not None: return res
    return None

def main():
    lines = sys.stdin.read().splitlines()
    lines = [l for l in lines if l.strip() != '']
    if not lines: return
    R, C = map(int, lines[0].split()[:2])
    row_clues = [[int(x) for x in lines[1 + i].split()] for i in range(R)]
    col_clues = [[int(x) for x in lines[1 + R + i].split()] for i in range(C)]
    grid = []
    for i in range(R):
        s = lines[1 + R + C + i].strip()
        grid.append([1 if ch == '#' else 0 if ch == '.' else -1 for ch in s[:C]])
    sol = solve(grid, row_clues, col_clues)
    if sol is None: sol = grid
    sys.stdout.write('\n'.join(''.join('#' if v == 1 else '.' for v in row) for row in sol) + '\n')

if __name__ == '__main__':
    main()
