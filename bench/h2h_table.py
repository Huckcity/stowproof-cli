#!/usr/bin/env python3
"""Compare two judged result folders problem by problem (same judge for both).
Usage: h2h_table.py STOWPROOF_DIR PACKINGSOLVER_DIR [--md out.md]"""
import argparse, glob, json, os, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/judge")
from judge import judge_one

ap = argparse.ArgumentParser(); ap.add_argument("a"); ap.add_argument("b"); ap.add_argument("--md"); args = ap.parse_args()
per = defaultdict(list)
cpu_b = []
invalid = {"a": 0, "b": 0}
for pb in glob.glob(os.path.join(args.b, "*.json")):
    name = os.path.basename(pb)
    pa = os.path.join(args.a, name)
    if not os.path.exists(pa):
        continue
    na, stem, va, cv, ea, _ = judge_one(pa, 0.0)
    nb, _, vb, _, eb, _ = judge_one(pb, 0.0)
    if ea: invalid["a"] += 1; va = 0
    if eb: invalid["b"] += 1; vb = 0
    per[stem].append((va / cv * 100, vb / cv * 100))
    cpu_b.append(json.load(open(pb)).get("cpu_seconds", 0))
rows = ["| Set | Problems | Stowproof % | PackingSolver % | Stowproof better | PackingSolver better | Equal |", "|---|---|---|---|---|---|---|"]
T = [0, 0, 0, 0, 0, 0]
for stem in sorted(per, key=lambda s: int(s[2:])):
    r = per[stem]
    n = len(r); a = sum(x[0] for x in r) / n; b = sum(x[1] for x in r) / n
    wa = sum(1 for x in r if x[0] > x[1] + 1e-9); wb = sum(1 for x in r if x[1] > x[0] + 1e-9); eq = n - wa - wb
    rows.append(f"| {stem} | {n} | {a:.2f} | {b:.2f} | {wa} | {wb} | {eq} |")
    T = [T[0] + n, T[1] + a * n, T[2] + b * n, T[3] + wa, T[4] + wb, T[5] + eq]
rows.append(f"| **all** | {T[0]} | {T[1] / T[0]:.2f} | {T[2] / T[0]:.2f} | {T[3]} | {T[4]} | {T[5]} |")
out = "\n".join(rows)
print(out)
print(f"invalid plans: stowproof {invalid['a']}, packingsolver {invalid['b']}; packingsolver mean CPU {sum(cpu_b) / len(cpu_b):.2f}s (time-limited runs get >= the Stowproof budget)")
if args.md:
    open(args.md, "w").write(out + "\n")
