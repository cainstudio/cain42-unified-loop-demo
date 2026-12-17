"""Scores and planned tests. usage: analyze.py RESULTS_DIR"""
import glob, gzip, json, random, sys
from collections import defaultdict
S, W, F = defaultdict(dict), defaultdict(dict), defaultdict(dict)
files = sorted(glob.glob(sys.argv[1] + "/seed_*.jsonl.gz"), key=lambda p: int(p.split("_")[-1].split(".")[0]))
for p in files:
    seed = int(p.split("_")[-1].split(".")[0]); g = defaultdict(list)
    for l in gzip.open(p, "rt"): d, n, i, ok, w, q = json.loads(l); g[d, n].append((ok, w))
    for k, v in g.items():
        S[k][seed] = 100 * sum(a for a, _ in v) / len(v); W[k][seed] = sum(b for _, b in v) / len(v)
        F[k][seed] = 100 * sum(a for a, _ in v[:20]) / 20
seeds = sorted(S["lists", "FULL"]); N = len(seeds); mean = lambda v: sum(v) / len(v)
print(f"seeds {seeds[0]}-{seeds[-1]} ({N})\n\n| Tasks | System | Solved | First 20 tasks | Operations per task |\n|---|---|---:|---:|---:|")
for k in sorted(S, key=lambda k: (["lists", "flat", "text"].index(k[0]), -mean(S[k].values()))):
    print(f"| {k[0]} | {k[1]} | {mean(S[k].values()):.1f}% | {mean(F[k].values()):.1f}% | {mean(W[k].values()):,.0f} |")
def test(a, b, shift=0.0):
    d = [S[a][s] - S[b][s] for s in seeds]; r = random.Random(42)
    bs = sorted(mean(r.choices(d, k=N)) for _ in range(10000)); e = [x + shift for x in d]; m = mean(e)
    # one-sided sign-flip test, 100,000 random flips
    p = (1 + sum(mean([x if r.random() < .5 else -x for x in e]) >= m - 1e-12 for _ in range(100000))) / 100001
    return mean(d), bs[249], bs[9749], sum(x > 0 for x in d), sum(x < 0 for x in d), p
T = [("T1 before and after: FULL beats BLIND (lists)", ("lists", "FULL"), ("lists", "BLIND"), 5),
     ("T2a whole beats part: FULL beats LEARN (lists)", ("lists", "FULL"), ("lists", "LEARN"), 3),
     ("T2b whole beats part: FULL beats INVENT (lists)", ("lists", "FULL"), ("lists", "INVENT"), 3),
     ("T3 inheritance: FULL beats FORGET (lists)", ("lists", "FULL"), ("lists", "FORGET"), 5),
     ("T4 transfer: TRANSFER beats FRESH (text)", ("text", "TRANSFER"), ("text", "FRESH"), 5),
     ("T5 rescue: UNRELATED+DOUBT beats UNRELATED (text)", ("text", "UNRELATED+DOUBT"), ("text", "UNRELATED"), 5),
     ("T6 price: TRANSFER+DOUBT loses under 5 points to TRANSFER (text)", ("text", "TRANSFER+DOUBT"), ("text", "TRANSFER"), None)]
R = [(n, bar, test(a, b, 5.0 if bar is None else 0.0)) for n, a, b, bar in T]
order = sorted(range(len(R)), key=lambda i: R[i][2][5]); holm, hi = {}, 0
for j, i in enumerate(order): hi = max(hi, min(1, R[i][2][5] * (len(R) - j))); holm[i] = hi
print("\n| Planned test | Difference in points [95% interval] | Seeds up / down | Corrected p | Verdict |\n|---|---|---|---|---|")
for i, (n, bar, (m, lo, hi_, up, dn, p)) in enumerate(R):
    ok = holm[i] < .05 and ((m >= bar and lo > 0) if bar else lo > -5)
    print(f"| {n} | {m:+.1f} [{lo:+.1f}, {hi_:+.1f}] | {up} / {dn} | {holm[i]:.2g} | {'Supported' if ok else 'Not supported'} |")
print("\nReported without a verdict (points):")
for n, a, b in [("nothing shared: FULL - BLIND", ("flat", "FULL"), ("flat", "BLIND")), 
                ("wrong memory: UNRELATED - BLIND (text)", ("text", "UNRELATED"), ("text", "BLIND")),
                ("wrong memory, doubted: UNRELATED+DOUBT - FRESH (text)", ("text", "UNRELATED+DOUBT"), ("text", "FRESH")),
                ("scrambled memory: SHUFFLED - BLIND (text)", ("text", "SHUFFLED"), ("text", "BLIND")),
                ("three times the work: FRESH - BLIND3X (text)", ("text", "FRESH"), ("text", "BLIND3X"))]:
    m, lo, h, up, dn, _ = test(a, b); print(f"- {n}: {m:+.1f} [{lo:+.1f}, {h:+.1f}], seeds {up} up / {dn} down")
tot = sum(W["lists", "FULL"].values()) * 80 / N; per = mean(W["text", "TRANSFER"].values()); fr = mean(W["text", "FRESH"].values())
print(f"- operations per text task: TRANSFER {per:,.0f}, FRESH {fr:,.0f}; charging TRANSFER for all the list work behind its memory: {per + tot / 40:,.0f}")
