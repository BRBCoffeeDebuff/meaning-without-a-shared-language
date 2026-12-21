#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
w="${1:?absolute path for the workspace}"
dest="$w/output"
mkdir -p "$dest"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python extract_ur3.py --raw "$w" --output "$w" --exclude exclude195.txt
for k in test_seals controls replication archive_checks forecast_checks clean_items disjoint; do
  f="$k"
  if [[ "$k" == test_seals ]]; then f=results; fi
  python "$k.py" "$w/ur3.tsv" "$dest/$f.json"
done
python persepolis.py "$dest/persepolis.json"
python layout.py "$dest/layout.json"
python check.py "$w/ur3.tsv" "$dest"
for f in results controls replication archive_checks forecast_checks clean_items disjoint persepolis layout; do
  cmp "$dest/$f.json" "$f.json"
done
