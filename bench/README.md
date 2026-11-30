# Checking Stowproof's benchmark results yourself

These scripts are the independent judge behind the numbers on
[stowproof.com/benchmarks](https://stowproof.com/benchmarks/). They do not use any Stowproof code:
they rebuild each instance from the original benchmark file and check every box in every plan.

1. `bench/fetch-corpus.sh` downloads the instances and best known values (BR0–15 and Ivancic et al.)
   from [fontanf/packingsolver](https://github.com/fontanf/packingsolver) (MIT) into `bench/tools/`.
2. Download `stowproof-benchmark-plans-<version>.tar.gz` from the matching release and unpack it in `bench/`.
3. `python3 bench/judge/judge.py bench/plans/br-nosupport`, then
   `python3 bench/judge/judge.py bench/plans/br-fullsupport --support 1` and
   `python3 bench/judge/judge_multi.py bench/plans/ivancic`.

The judge prints the per-set table: valid plans, average volume used, best known, gap. Any plan that
breaks a rule (outside the walls, overlapping, more copies than exist, a disallowed orientation, a
box not fully supported in the full-support run) scores zero and is listed.

The scripts in this folder are MIT licensed.
