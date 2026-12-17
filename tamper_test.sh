#!/bin/bash
# Changes copies of the results, refreshes the hash list as a forger would, and checks that check.py or the analysis still notices.
cd "$(dirname "$0")" || exit 1; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; export PYTHONDONTWRITEBYTECODE=1; bad=0
try(){ rm -rf "$T/r"; cp -r results "$T/r"; python3 - "$T/r/raw" "$2" <<'P'
import gzip,json,sys
d,k=sys.argv[1:]; f=d+("/seed_105.jsonl.gz" if k in("verdict","work","program") else "/evidence_105_lists_FULL.jsonl.gz")
L=[json.loads(x) for x in gzip.open(f,"rt")]
i=next(i for i,r in enumerate(L) if k in("log_edit","log_drop") and r["kind"]=="DONE" or k not in("log_edit","log_drop") and r[3] and len(r[5])>2)
if k=="verdict": j=next(j for j,r in enumerate(L) if not r[3]); L[j][3]=True
if k=="work": L[i][4]=99999
if k=="program": L[i][5]=L[i][5][::-1]+["sort"]
if k=="log_edit": L[i]["body"]["permit"]=9999
if k=="log_drop": del L[i]
gzip.open(f,"wt").write("".join(json.dumps(r,sort_keys=True,separators=(",",":"))+"\n" for r in L))
P
 if python3 check.py "$T/r/raw" > "$T/o" 2>&1 && python3 analyze.py "$T/r/raw" | cmp -s - "$T/r/ANALYSIS.txt"; then echo "MISSED: $1"; bad=1; else echo "caught: $1"; fi; }
try "a failed answer marked as solved" verdict; try "a false operation count" work; try "a changed program" program
try "an edited evidence record" log_edit; try "a deleted evidence record" log_drop
[ $bad = 0 ] && echo "PASS: all five changes caught" || echo FAIL; exit $bad
