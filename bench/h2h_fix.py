#!/usr/bin/env python3
"""Second pass for the PackingSolver head-to-head: re-run every instance that hit its wall limit
with less than MIN_CPU CPU-seconds, with a longer wall limit, so each run gets at least the CPU
budget Stowproof had. Keeps the better-funded run.  Usage: h2h_fix.py OUT_DIR [--min-cpu 4.9] [--jobs 8]"""
import argparse, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import concurrent.futures as cf
from h2h_packingsolver import run

ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--min-cpu", type=float, default=4.9); ap.add_argument("--jobs", type=int, default=8)
a = ap.parse_args()
for rnd in range(4):
    todo = []
    for p in glob.glob(os.path.join(a.out, "*.json")):
        r = json.load(open(p))
        if r["cpu_seconds"] < a.min_cpu and r["seconds"] >= r.get("limit", 7.5) - 0.3:
            s, i = r["instance"][2:].split("_")
            wall = r.get("limit", 7.5) * min(3.0, 1.15 * a.min_cpu / max(r["cpu_seconds"], 0.5))
            todo.append((int(s), int(i), round(wall, 2)))
    print(f"round {rnd}: {len(todo)} runs short of {a.min_cpu} CPU-s", flush=True)
    if not todo:
        break
    with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        futs = []
        for k, (s, i, wall) in enumerate(todo):
            futs.append(ex.submit(lambda s=s, i=i, wall=wall, core=k % a.jobs: (run((s, i, wall, core, a.out)), wall)))
        for f in cf.as_completed(futs):
            (s, i, n, cpu, w, rc), wall = f.result()
            p = os.path.join(a.out, f"BR{s}_{i}.json")
            r = json.load(open(p)); r["limit"] = wall; json.dump(r, open(p, "w"))
            print(f"BR{s}_{i} wall-limit={wall} cpu={cpu:.1f}", flush=True)
