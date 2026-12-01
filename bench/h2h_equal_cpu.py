#!/usr/bin/env python3
"""Run Stowproof on every problem PackingSolver ran, with exactly the CPU seconds PackingSolver got
on that problem (`--cpu-time`, one thread, pinned to one core like PackingSolver's runs).
Usage: h2h_equal_cpu.py PS_DIR OUT_DIR [--bin target/release/stowproof] [--jobs 8]"""
import argparse, concurrent.futures as cf, glob, json, os, subprocess, threading

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "tools", "packingsolver", "data", "box_raw")
ap = argparse.ArgumentParser(); ap.add_argument("ps"); ap.add_argument("out")
ap.add_argument("--bin", default=os.path.join(HERE, "..", "target", "release", "stowproof")); ap.add_argument("--jobs", type=int, default=8)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
jobs = []
for p in sorted(glob.glob(os.path.join(a.ps, "*.json"))):
    r = json.load(open(p))
    s, i = r["instance"][2:].split("_")
    f = os.path.join(RAW, "bischoff1995" if 1 <= int(s) <= 7 else "davies1999", f"BR{s}.txt")
    jobs.append((f, int(i), max(0.5, r["cpu_seconds"])))
cores = list(range(a.jobs)); lock = threading.Lock(); done = [0]
def run(job):
    f, i, t = job
    with lock:
        core = cores.pop()
    try:
        subprocess.run(["taskset", "-c", str(core), a.bin, "bench", f, "--out", a.out, "-t", f"{t:.3f}", "--jobs", "1", "--only", str(i), "--cpu-time"],
                       capture_output=True, text=True)
    finally:
        with lock:
            cores.append(core); done[0] += 1
            if done[0] % 100 == 0:
                print(f"{done[0]}/{len(jobs)}", flush=True)
with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
    list(ex.map(run, jobs))
