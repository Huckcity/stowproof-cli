#!/usr/bin/env python3
"""Judge multi-container results on the Ivancic et al. (1989) instances (OR-Library thpack9).

Rebuilds each instance from the raw file, checks every container of every plan (allowed
orientation, inside the walls, no overlap, counts, every box packed) and compares the number of
containers with the volume lower bound ceil(total box volume / container volume).
Usage: judge_multi.py RESULTS_DIR [--table out.md]
"""
import argparse, glob, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from judge import parse_thpack, orientations, DATA

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("results"); ap.add_argument("--table"); a = ap.parse_args()
    probs = parse_thpack(os.path.join(DATA, "box_raw", "ivancic1989", "thpack9.txt"), multi=True)
    rows = []; bad = 0
    for path in sorted(glob.glob(os.path.join(a.results, "*.json")), key=lambda p: int(p.rsplit("_", 1)[1][:-5])):
        res = json.load(open(path)); idx = int(res["instance"].rsplit("_", 1)[1])
        (L, W, H), types = probs[idx - 1]
        errors = []; used = [0] * len(types)
        for load in res["solution"]["loads"]:
            boxes = []
            for p in load["placements"]:
                t = p["item"]; dims, flags, q = types[t]; d = (p["dx"], p["dy"], p["dz"])
                if d not in orientations(dims, flags): errors.append(f"item {t} bad orientation")
                x, y, z = p["x"], p["y"], p["z"]
                if min(x, y, z) < 0 or x + d[0] > L or y + d[1] > W or z + d[2] > H: errors.append("outside")
                used[t] += 1; boxes.append((x, y, z, x + d[0], y + d[1], z + d[2]))
            boxes.sort()
            for i in range(len(boxes)):
                for j in range(i + 1, len(boxes)):
                    b, c = boxes[i], boxes[j]
                    if c[0] >= b[3]: break
                    if b[1] < c[4] and c[1] < b[4] and b[2] < c[5] and c[2] < b[5]: errors.append("overlap")
        for t, (_, _, q) in enumerate(types):
            if used[t] != q: errors.append(f"item {t}: packed {used[t]} of {q}")
        vol = sum(d[0] * d[1] * d[2] * q for d, _, q in types)
        lb = math.ceil(vol / (L * W * H))
        n = len(res["solution"]["loads"])
        if errors: bad += 1; print(f"INVALID {idx}: {errors[:3]}", file=sys.stderr)
        rows.append((idx, n, lb, not errors, res.get("seconds", 0)))
    tot_n = sum(r[1] for r in rows); tot_lb = sum(r[2] for r in rows)
    at_lb = sum(1 for r in rows if r[1] == r[2])
    out = ["| Instances | valid | containers used | volume lower bound | at the bound | s/inst |", "|---|---|---|---|---|---|",
           f"| {len(rows)} | {len(rows) - bad} | {tot_n} | {tot_lb} | {at_lb} | {sum(r[4] for r in rows) / max(1, len(rows)):.1f} |"]
    print("\n".join(out))
    if a.table: open(a.table, "w").write("\n".join(out) + "\n")
    sys.exit(1 if bad else 0)

if __name__ == "__main__": main()
