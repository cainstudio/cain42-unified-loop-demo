"""Independent check of the raw results. The 14 operations are written again here from their descriptions, sharing no code with domains.py.
usage: check.py RESULTS_DIR [--replay SEED ...]"""
import glob, gzip, json, sys
from gate import check_log
from loop import GENS, LIMIT, TASKS
def op(o, v, text):
    n = len(v); z = (lambda l: "".join(l)) if text else tuple
    if o == "reverse": return z([v[n - 1 - i] for i in range(n)])
    if o == "sort":
        l = []
        for c in v:
            i = 0
            while i < len(l) and l[i] <= c: i += 1
            l.insert(i, c)
        return z(l)
    if o == "unique": return z([v[i] for i in range(n) if v[i] not in v[:i]])
    if o == "droptop": return z([v[i] for i in range(1, n)])
    if o == "dropend": return z([v[i] for i in range(n - 1)])
    if o == "half": return z([v[i] for i in range(n) if 2 * i < n])
    if o == "rotate": return z([v[(i + 1) % n] for i in range(n)])
    if o == "repeat": return z([v[i % n] for i in range(min(2 * n, 24))])
    if o == "swap": return z([v[i ^ 1] if (i ^ 1) < n else v[i] for i in range(n)])
    if o == "odd": return z([v[i] for i in range(n) if i % 2 == 0])
    if o == "mirror": return z([v[i] if i < n else v[2 * n - 1 - i] for i in range(min(2 * n, 24))])
    if o == "firstlast": return z([v[0], v[n - 1]]) if n else v
    k = {"next": 1, "jump": 13}[o]
    return z([chr((ord(c) - 97 + k) % 26 + 97) for c in v]) if text else z([(c + 1) % 50 if o == "next" else 3 * c % 50 for c in v])
import random
from domains import OPS, make_task, make_world
def tasks(seed):  # task sets rebuilt from the seed, then used only as data
    R = lambda n: random.Random(f"cain-loop/{seed}/{n}"); w = make_world(R("world")); out = {}
    for name, dom, ww, n in (("lists", "lists", w, GENS * TASKS), ("flat", "lists", None, GENS * TASKS), ("text", "text", w, 2 * TASKS)):
        r = R(name); out[name] = [make_task(dom, ww, r) for _ in range(n)]
    return out
bad, n, logs = [], 0, 0
for p in sorted(glob.glob(sys.argv[1] + "/seed_*.jsonl.gz")):
    seed = int(p.split("_")[-1].split(".")[0]); T = tasks(seed)
    for l in gzip.open(p, "rt"):
        d, arm, i, ok, work, prog = json.loads(l); k = T[d][i]; n += 1
        def fits(X, Y):
            for x, y in zip(X, Y):
                for o in prog: x = op(o, x, d == "text")
                if x != y: return False
            return True
        if ok != (bool(prog) and fits(k["x"], k["y"]) and fits(k["hx"], k["hy"])): bad.append(f"seed {seed} {d} {arm} task {i}: verdict differs")
        if work > LIMIT * (3 if arm == "BLIND3X" else 1): bad.append(f"seed {seed} {d} {arm} task {i}: over the limit")
for p in sorted(glob.glob(sys.argv[1] + "/evidence_*.jsonl.gz")):
    logs += 1; bad += [f"{p}: {b}" for b in check_log([json.loads(l) for l in gzip.open(p, "rt")])]
if "--replay" in sys.argv:
    from loop import one_seed
    for s in map(int, sys.argv[sys.argv.index("--replay") + 1:]):
        rows, _ = one_seed(s); new = [[d, a, i, ok, w, list(q or ())] for (d, a), v in sorted(rows.items()) for i, (ok, w, q) in enumerate(v)]
        old = [json.loads(l) for l in gzip.open(f"{sys.argv[1]}/seed_{s}.jsonl.gz", "rt")]
        print(f"seed {s} run again:", "identical" if new == old else "DIFFERENT"); bad += [] if new == old else [f"seed {s}: replay differs"]
print(f"{n:,} answers rechecked with separately written operations, {logs} evidence logs rechecked, {len(bad)} problems"); print("\n".join(bad[:20])); sys.exit(bool(bad))
