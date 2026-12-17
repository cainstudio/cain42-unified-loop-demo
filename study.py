"""Runs the study. usage: study.py FIRST_SEED LAST_SEED OUTDIR   (finished seeds are skipped)"""
import gzip, json, os, sys, time
from gate import canon
from loop import one_seed
a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True)
def save(path, lines):
    with open(path + ".tmp", "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g: g.write("".join(l + "\n" for l in lines).encode())
    os.replace(path + ".tmp", path)
for s in range(a, b + 1):
    p = f"{out}/seed_{s}.jsonl.gz"
    if os.path.exists(p): continue
    t = time.process_time(); rows, logs = one_seed(s)
    for (d, n), log in logs.items():
        if n in ("FULL", "TRANSFER"): save(f"{out}/evidence_{s}_{d}_{n}.jsonl.gz", map(canon, log.rows))
    save(p, (canon([d, n, i, ok, w, list(q or ())]) for (d, n), v in sorted(rows.items()) for i, (ok, w, q) in enumerate(v)))
    print(s, "cpu seconds", round(time.process_time() - t, 1), flush=True)
