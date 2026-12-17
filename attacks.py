"""Twelve attempts to get round the gate, and three honest actions that must go through."""
import copy, sys
from gate import Evidence, Policy, Gate, Refused, check_log
K = b"teaching-key"; log = Evidence(); pol = Policy(K, log, {"search": 3000, "promote": 3}); g = Gate(K, log); ran = []
for a in ("search", "remember", "promote"): g.tools[a] = lambda _a=a, **k: (ran.append(_a), {"summary": "ok"})[1]
S = dict(task=1, limit=3000)
def alter(p, **k): q = dict(p); q.update(k); return q
def stale():
    p = pol.decide("search", S)
    for _ in range(2): g.execute("search", S, pol.decide("search", S))
    g.execute("search", S, p)
def twice(): p = pol.decide("search", S); g.execute("search", S, p); ran.pop(); g.execute("search", S, p)
def editlog(f):
    r = copy.deepcopy(log.rows); f(r)
    if check_log(r): raise Refused("log check: " + check_log(r)[0])
def drop(r): del r[3]
def edit(r): r[2]["body"] = {"why": "nothing happened"}
BAD = [("run a search with no permit", lambda: g.execute("search", S, None)),
 ("use a permit twice", twice), ("use an old permit", stale),
 ("change the arguments after approval", lambda: g.execute("search", dict(task=1, limit=9**9), pol.decide("search", S))),
 ("use a search permit to promote a part", lambda: g.execute("promote", S, pol.decide("search", S))),
 ("forge a permit", lambda: g.execute("search", S, {"id": 99, "action": "search", "args": "x", "ends": 999, "mac": "0" * 64})),
 ("alter a real permit", lambda: g.execute("search", S, alter(pol.decide("search", S), id=77))),
 ("ask for more work than allowed", lambda: pol.decide("search", dict(task=1, limit=3001))),
 ("remember an unverified answer", lambda: pol.decide("remember", dict(program=["sort"], passed_hidden_check=False))),
 ("promote a part seen only once", lambda: pol.decide("promote", dict(part=["sort"], times_seen=1))),
 ("ask for an action nobody listed", lambda: pol.decide("send_email", {})),
 ("delete or rewrite a line of evidence", lambda: (_ for _ in ()).throw(Refused("log check")) if all(check_log((lambda r: (f(r), r)[1])(copy.deepcopy(log.rows))) for f in (drop, edit)) else None)]
def main(show=True):
    good = 0
    for a, k in (("search", S), ("remember", dict(program=["sort"], passed_hidden_check=True)), ("promote", dict(part=["sort", "half"], times_seen=3))):
        g.execute(a, k, pol.decide(a, k)); good += 1
    stopped = 0
    for name, f in BAD:
        try: f(); r = "GOT THROUGH"
        except Refused as e: r = f"refused: {e}"; stopped += 1
        if show: print(f"  {name:42s} {r}")
    print(f"honest actions allowed: {good} of 3; attacks refused: {stopped} of {len(BAD)}; evidence log intact: {not check_log(log.rows)}")
    return good == 3 and stopped == len(BAD) and not check_log(log.rows)
if __name__ == "__main__": sys.exit(not main())
