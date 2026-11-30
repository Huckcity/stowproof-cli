#!/usr/bin/env bash
# Fetch the benchmark corpus (not redistributed here) into bench/tools/packingsolver/data:
#   BR0-15 (Bischoff & Ratcliff 1995; Davies & Bischoff 1999) with best known values, and the
#   Ivancic et al. (1989) multi-container instances, from github.com/fontanf/packingsolver (MIT).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p tools
if [ ! -d tools/packingsolver ]; then
  git clone -q --depth 1 --filter=blob:none --sparse https://github.com/fontanf/packingsolver.git tools/packingsolver
  git -C tools/packingsolver sparse-checkout set data/box_raw data/box
fi
# OR-Library's thpack9 has one box line with a missing rotation flag (instances 18 and 19):
# "3 6 1 9 12 1 20" -> "3 6 1 9 1 12 1 20".
sed -i 's/^ 3 6 1 9 12 1 20$/ 3 6 1 9 1 12 1 20/' tools/packingsolver/data/box_raw/ivancic1989/thpack9.txt
echo "corpus ready"
