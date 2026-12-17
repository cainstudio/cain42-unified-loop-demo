#!/bin/bash
# Offline check. Python 3.10+ only. usage: ./verify.sh [--full]   (--full runs all 24 seeds again: about 4 minutes of processor time)
cd "$(dirname "$0")" || exit 1; e=0; T=$(mktemp); trap 'rm -f "$T"' EXIT; export PYTHONDONTWRITEBYTECODE=1
sha256sum --quiet -c SHA256SUMS && echo "file hashes: match" || e=1
sha256sum --quiet -c FROZEN.sha256 && echo "plan and code: unchanged since the plan was published" || e=1
[ "$1" = --full ] && s=$(seq 101 124) || s=101
python3 check.py results/raw --replay $s || e=1
python3 analyze.py results/raw > "$T" && cmp -s "$T" results/ANALYSIS.txt && echo "tables and tests: reproduced exactly" || { echo "tables and tests: DIFFER"; e=1; }
python3 attacks.py | tail -1; [ "${PIPESTATUS[0]}" = 0 ] || e=1
[ $e = 0 ] && echo PASS || echo FAIL; exit $e
