#!/usr/bin/env python3
"""Independent judge for Stowproof benchmark results.

Rebuilds every instance from the original benchmark file (not from the result's copy of the
problem), checks each placed box (allowed orientation, inside the container, no overlap, counts,
optional support fraction) and scores the packed volume against the best known values.

Usage: judge.py RESULTS_DIR [--support F] [--table out.md]
"""
import argparse
import csv
import glob
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "tools", "packingsolver", "data")


def parse_thpack(path, multi=False):
    toks = open(path).read().split()
    pos = 0

    def nxt():
        nonlocal pos
        v = int(toks[pos])
        pos += 1
        return v

    probs = []
    for _ in range(nxt()):
        nxt()
        if not multi:
            nxt()
        L, W, H = nxt(), nxt(), nxt()
        types = []
        for _ in range(nxt()):
            nxt()
            d1, f1, d2, f2, d3, f3, q = (nxt() for _ in range(7))
            types.append(((d1, d2, d3), (f1, f2, f3), q))
        probs.append(((L, W, H), types))
    return probs


def orientations(dims, flags):
    out = set()
    for k in range(3):
        if not flags[k]:
            continue
        a, b = [dims[i] for i in range(3) if i != k]
        out.add((a, b, dims[k]))
        out.add((b, a, dims[k]))
    return out


def best_known():
    bk = {}
    p = os.path.join(DATA, "box", "data_knapsack_bischoff1995_davies1999.csv")
    for row in csv.DictReader(open(p)):
        # bischoff1995/BR1.txt_1 -> BR1_1
        name = row["Path"].split("/")[1].replace(".txt", "")
        bk[name] = int(row["Best known solution value"])
    return bk


def source_file(stem):
    for sub in ("bischoff1995", "davies1999"):
        p = os.path.join(DATA, "box_raw", sub, stem + ".txt")
        if os.path.exists(p):
            return p
    raise FileNotFoundError(stem)


_cache = {}


def instance(stem, idx):
    if stem not in _cache:
        _cache[stem] = parse_thpack(source_file(stem))
    return _cache[stem][idx - 1]


def judge_one(path, support):
    res = json.load(open(path))
    name = res["instance"]
    stem, idx = name.rsplit("_", 1)
    (L, W, H), types = instance(stem, int(idx))
    errors = []
    loads = res["solution"]["loads"]
    if len(loads) > 1:
        errors.append("more than one container")
    used = defaultdict(int)
    boxes = []
    for load in loads:
        for p in load["placements"]:
            t = p["item"]
            if t < 0 or t >= len(types):
                errors.append(f"bad item {t}")
                continue
            dims, flags, q = types[t]
            d = (p["dx"], p["dy"], p["dz"])
            if d not in orientations(dims, flags):
                errors.append(f"item {t} dims {d} not allowed")
            x, y, z = p["x"], p["y"], p["z"]
            if x < 0 or y < 0 or z < 0 or x + d[0] > L or y + d[1] > W or z + d[2] > H:
                errors.append(f"box outside container at {(x, y, z)}")
            used[t] += 1
            boxes.append((x, y, z, x + d[0], y + d[1], z + d[2]))
    for t, n in used.items():
        if n > types[t][2]:
            errors.append(f"item {t}: {n} placed > {types[t][2]}")
    boxes.sort()
    for i in range(len(boxes)):
        a = boxes[i]
        for j in range(i + 1, len(boxes)):
            b = boxes[j]
            if b[0] >= a[3]:
                break
            if a[1] < b[4] and b[1] < a[4] and a[2] < b[5] and b[2] < a[5]:
                errors.append(f"overlap {a} {b}")
    if support > 0:
        tops = defaultdict(list)
        for b in boxes:
            tops[b[5]].append(b)
        for b in boxes:
            if b[2] == 0:
                continue
            area = (b[3] - b[0]) * (b[4] - b[1])
            have = 0
            for o in tops.get(b[2], []):
                ix = min(o[3], b[3]) - max(o[0], b[0])
                iy = min(o[4], b[4]) - max(o[1], b[1])
                if ix > 0 and iy > 0:
                    have += ix * iy
            if have < support * area - 1e-9:
                errors.append(f"box at {b[:3]} supported {have}/{area}")
    vol = sum((b[3] - b[0]) * (b[4] - b[1]) * (b[5] - b[2]) for b in boxes)
    return name, stem, vol, L * W * H, errors, res.get("seconds", 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--support", type=float, default=0.0)
    ap.add_argument("--table")
    a = ap.parse_args()
    bk = best_known()
    per = defaultdict(list)
    bad = 0
    for path in sorted(glob.glob(os.path.join(a.results, "*.json"))):
        name, stem, vol, cvol, errors, secs = judge_one(path, a.support)
        if errors:
            bad += 1
            print(f"INVALID {name}: {errors[:3]}", file=sys.stderr)
            vol = 0
        b = bk.get(name)
        per[stem].append((vol / cvol * 100, (b / cvol * 100) if b else None, secs, not errors))
    order = sorted(per, key=lambda s: int(s[2:]))
    lines = ["| Set | n | valid | Stowproof vol % | best known % | gap (pt) | s/inst |", "|---|---|---|---|---|---|---|"]
    tot = []
    for s in order:
        rows = per[s]
        n = len(rows)
        v = sum(r[0] for r in rows) / n
        bks = [r[1] for r in rows if r[1] is not None]
        b = sum(bks) / len(bks) if bks else float("nan")
        secs = sum(r[2] for r in rows) / n
        valid = sum(1 for r in rows if r[3])
        tot.append((v, b, n))
        lines.append(f"| {s} | {n} | {valid} | {v:.2f} | {b:.2f} | {b - v:.2f} | {secs:.1f} |")
    if tot:
        N = sum(t[2] for t in tot)
        v = sum(t[0] * t[2] for t in tot) / N
        b = sum(t[1] * t[2] for t in tot) / N
        lines.append(f"| **all** | {N} | {N - bad} | {v:.2f} | {b:.2f} | {b - v:.2f} | |")
    out = "\n".join(lines)
    print(out)
    if a.table:
        open(a.table, "w").write(out + "\n")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
