#!/usr/bin/env bash
# Usage: bash reproduce.sh /absolute/path/to/new-workspace [/absolute/path/to/results]
set -euo pipefail
cd "$(dirname "$0")"
W="${1:?supply an absolute path to a private working directory}"
O="${2:-$W/output}"
mkdir -p "$W" "$O"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
if [[ "${CACHED:-0}" != 1 ]]; then
    python ../geometry-pilot/download.py "$W/raw_maya"
    python prepare_linearb.py "$W/inputs_linearb"
else
    python prepare_linearb.py "$W/inputs_linearb" --source "$W/inputs_linearb/tablets.csv"
fi
python prepare.py "$W" --shapes
python egypt_ud.py "$W/inputs_egypt"
python egypt_roles.py "$W/inputs_egypt"
python cuneiform.py --output "$W/inputs_cuneiform" --manifest akkadian-manifest.tsv
python export_occakk.py --input "$W/inputs_cuneiform"
python replicate_akkadian.py --first "$W/inputs_cuneiform" --output "$W/inputs_replication" --manifest replication-A.tsv
python replicate_akkadian.py --first "$W/inputs_cuneiform" --previous "$W/inputs_replication" --output "$W/inputs_replication2" --manifest replication-B.tsv
python royal_akkadian.py --prior "$W/inputs_cuneiform" "$W/inputs_replication" "$W/inputs_replication2" --output "$W/inputs_royal" --manifest royal-manifest.tsv
python royal_akkadian.py --prior "$W/inputs_cuneiform" "$W/inputs_replication" "$W/inputs_replication2" "$W/inputs_royal" --start 400 --count 427 --output "$W/inputs_royal2" --manifest reserve-manifest.tsv
g++ -O3 -shared -std=c++17 -fPIC swaps.cpp -o "$W/inputs_root/swaps.so"
python analysis.py "$W" "$O/results.json"
python label_audit.py "$W" > "$O/label_audit.json"
python story_check.py "$W" "$O/story_check.json"
python occurrence.py "$W" "$O/occurrence.json"
python replication.py "$W" "$O/replication.json"
python royal.py "$W" "$O/royal.json"
python reserve.py "$W" "$O/reserve.json"
python diagnostics.py "$W" "$O/diagnostics.json"
python calibration.py "$W" "$O/calibration.json"
for t in Maya LinearB Egypt Akkadian; do
    python nulls.py "$W" "$t" 199 20 "$O/null-$t.json"
done
python check.py "$W" "$O"
