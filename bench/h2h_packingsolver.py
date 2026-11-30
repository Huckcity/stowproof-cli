#!/usr/bin/env python3
"""Head-to-head: run PackingSolver's box solver (knapsack objective) on the BR instances, each run
pinned to one physical core, record the CPU time it actually got, and write results in the same
JSON shape Stowproof's `bench` writes, so bench/judge/judge.py scores both the same way.

Usage: h2h_packingsolver.py OUT_DIR --time 5 [--sets 1,8,15] [--only 1-10] [--jobs 8]
"""
import argparse
import concurrent.futures as cf
import csv
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PS = os.path.join(HERE, "tools", "psrc", "build", "src", "box", "packingsolver_box")
DATA = os.path.join(HERE, "tools", "packingsolver", "data", "box")


def instance_files(s, i):
    sub = "bischoff1995" if 1 <= s <= 7 else "davies1999"
    base = os.path.join(DATA, sub, f"BR{s}.txt_{i}")
    return base + "_items.csv", base + "_bins.csv"


def run(job):
    s, i, t, core, out = job
    items, bins = instance_files(s, i)
    cert = os.path.join(out, f"BR{s}_{i}.csv")
    cmd = ["taskset", "-c", str(core), "/usr/bin/time", "-f", "%U %S", PS, "--items", items, "--bins", bins,
           "--objective", "knapsack", "--time-limit", str(t), "--certificate", cert, "--only-write-at-the-end", "--verbosity-level", "0"]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    wall = time.time() - t0
    cpu = 0.0
    try:
        u, sy = p.stderr.strip().splitlines()[-1].split()
        cpu = float(u) + float(sy)
    except Exception:
        pass
    placements = []
    if os.path.exists(cert):
        for row in csv.DictReader(open(cert)):
            if row["TYPE"] != "ITEM":
                continue
            placements.append({"item": int(row["ID"]), "x": int(row["X"]), "y": int(row["Y"]), "z": int(row["Z"]),
                               "dx": int(row["LX"]), "dy": int(row["LY"]), "dz": int(row["LZ"])})
    res = {"instance": f"BR{s}_{i}", "solver": "packingsolver", "seconds": wall, "cpu_seconds": cpu,
           "solution": {"loads": [{"container": 0, "placements": placements}] if placements else [], "unpacked": []}}
    json.dump(res, open(os.path.join(out, f"BR{s}_{i}.json"), "w"))
    return s, i, len(placements), cpu, wall, p.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--time", type=float, default=5)
    ap.add_argument("--sets", default=",".join(str(s) for s in range(16)))
    ap.add_argument("--only", default="1-100")
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    lo, hi = (int(x) for x in a.only.split("-"))
    sets = [int(s) for s in a.sets.split(",")]
    jobs = [(s, i) for s in sets for i in range(lo, hi + 1)]
    cores = list(range(a.jobs))
    free = list(cores)
    done = 0
    with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        futs = {}
        it = iter(jobs)
        def submit():
            try:
                s, i = next(it)
            except StopIteration:
                return False
            core = free.pop()
            futs[ex.submit(run, (s, i, a.time, core, a.out))] = core
            return True
        for _ in range(a.jobs):
            if not submit():
                break
        while futs:
            for f in cf.as_completed(list(futs)):
                core = futs.pop(f)
                free.append(core)
                s, i, n, cpu, wall, rc = f.result()
                done += 1
                print(f"BR{s}_{i} items={n} cpu={cpu:.1f}s wall={wall:.1f}s rc={rc} ({done}/{len(jobs)})", flush=True)
                submit()
                break


if __name__ == "__main__":
    main()
