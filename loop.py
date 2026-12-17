"""The loop: search -> check on hidden examples -> remember -> learn -> invent -> inherit -> transfer."""
import heapq, math, random
from collections import Counter
from domains import OPS, DOMAINS, run, make_task, make_world
from gate import Evidence, Policy, Gate

LIMIT, GENS, TASKS, STEP, SEEN, MAXLEN, MAXCHUNK = 3000, 4, 20, 5, 3, 6, 8

class Memory:
    """What is passed on: the programs that worked, and the parts invented from them."""
    def __init__(self, programs=(), chunks=(), name="main"): self.name = name; self.programs, self.chunks = list(programs), list(chunks)
    def copy(self): return Memory(self.programs, self.chunks)
    def tokens(self): return [(o,) for o in self.order] + self.chunks
    def parse(self, prog):
        out, i = [], 0
        while i < len(prog):
            c = next((c for c in self.chunks if prog[i:i + 2] == c), prog[i:i + 1]); out.append(c); i += len(c)
        return out
    def weights(self, order, learn):
        self.order = order; toks = self.tokens(); n = len(toks)
        if not learn: return toks, (lambda prev: [math.log(n)] * n)
        uni, bi, ctx = Counter(), Counter(), Counter()
        for p in self.programs:
            prev = None
            for t in self.parse(p): uni[t] += 1; bi[prev, t] += 1; ctx[prev] += 1; prev = t
        tot = sum(uni.values()); cache = {}
        def cost(prev):
            if prev not in cache:
                u = [(uni[t] + 14 / n) / (tot + 14) for t in toks]
                cache[prev] = [-math.log((bi[prev, t] + 6 * q) / (ctx[prev] + 6)) for t, q in zip(toks, u)]
            return cache[prev]
        return toks, cost

def search(domain, x, y, toks, cost, limit):
    """Cheapest-first search. Work = single operations run on the example set; an invented part pays for each step inside it."""
    F = DOMAINS[domain]; heap, n, work, seen = [(0.0, 0, (), None, x)], 1, 0, {x}
    while heap:
        c, _, prog, prev, state = heapq.heappop(heap)
        for t, w in zip(toks, cost(prev)):
            if len(prog) + len(t) > MAXLEN: continue
            if work + len(t) > limit: return None, work
            s = state
            for o in t: f = F[o]; s = tuple([f(v) for v in s]); work += 1
            if s == y: return prog + t, work
            if s not in seen: seen.add(s); n += 1; heapq.heappush(heap, (c + w, n, prog + t, t, s))
    return None, work

def stream(domain, tasks, order, learn=True, invent=True, keep=True, twin=False, memory=None, limit=LIMIT, log=None):
    """One system working through GENS generations of tasks. It learns only from its own finished work, so learning costs no extra operations."""
    m = memory.copy() if memory else Memory(); base = m.copy(); log = log or Evidence()
    key = b"teaching-key"; pol, gate = Policy(key, log, {"search": limit, "promote": SEEN}), Gate(key, log)
    own = Memory(name="own") if twin else m  # twin: a second memory that holds only what this run found itself
    box = {"lead": 0}
    def t_search(task, limit):
        k = box["t"]; first = limit * 2 // 3 if twin else limit
        prog, work = search(domain, k["x"], k["y"], *box["w"][box["lead"]], first)
        if twin:
            if prog is None:
                other = 1 - box["lead"]; prog, more = search(domain, k["x"], k["y"], *box["w"][other], limit - first); work += more
                if prog is not None: box["lead"] = other
        ok = prog is not None and all(run(domain, prog, a) == b for a, b in zip(k["hx"], k["hy"]))
        return {"prog": prog, "work": work, "ok": ok, "summary": {"program": list(prog or ()), "work": work, "hidden_check": ok}}
    def t_remember(program, passed_hidden_check): [x.programs.append(tuple(program)) for x in mems()]; return {"summary": "stored"}
    def t_promote(part, times_seen, into): [x for x in mems() if x.name == into][0].chunks.append(tuple(part)); return {"summary": "new part"}
    def mems(): return [m, own] if twin else [m]
    gate.tools = {"search": t_search, "remember": t_remember, "promote": t_promote}
    def do(action, **args): return gate.execute(action, args, pol.decide(action, args))
    rows = []
    for i, k in enumerate(tasks):
        if i % TASKS == 0 and not keep: m = base.copy()
        if i % STEP == 0: box["w"] = [x.weights(order, learn) for x in mems()]
        box["t"] = k; r = do("search", task=i, limit=limit); rows.append((r["ok"], r["work"], r["prog"]))
        if r["ok"] and (learn or invent): do("remember", program=list(r["prog"]), passed_hidden_check=True)
        if invent and i % STEP == STEP - 1:
            for x in mems():
                pairs = Counter(p for q in x.programs for p in {q[j:j + 2] for j in range(len(q) - 1)})
                for p, c in sorted(pairs.items(), key=lambda z: (-z[1], z[0])):
                    if c >= SEEN and p not in x.chunks and len(x.chunks) < MAXCHUNK: do("promote", part=list(p), times_seen=c, into=x.name)
    return rows, m, log

def shuffled(m, rng):
    """Control: the same memory with the operation names swapped at random, so only its meaning is lost."""
    names = OPS[:]; rng.shuffle(names); d = dict(zip(OPS, names)); f = lambda p: tuple(d[o] for o in p)
    return Memory([f(p) for p in m.programs], [f(c) for c in m.chunks])

ARMS = {"BLIND": (0, 0, 1), "LEARN": (1, 0, 1), "INVENT": (0, 1, 1), "FULL": (1, 1, 1), "FORGET": (1, 1, 0)}
def one_seed(seed):
    """Every system in a comparison gets the same tasks, operation order and work limit."""
    R = lambda name: random.Random(f"cain-loop/{seed}/{name}"); out, logs = {}, {}
    order = OPS[:]; R("order").shuffle(order); n = GENS * TASKS
    world, other = make_world(R("world")), make_world(R("other"))
    r = R("lists"); A = [make_task("lists", world, r) for _ in range(n)]
    mem = {}
    for a, arm in ARMS.items(): out["lists", a], mem[a], logs["lists", a] = stream("lists", A, order, *arm)
    r = R("flat"); Z = [make_task("lists", None, r) for _ in range(n)]
    for a in ("BLIND", "FULL"): out["flat", a], _, _ = stream("lists", Z, order, *ARMS[a])
    r = R("otherlists"); O = [make_task("lists", other, r) for _ in range(n)]; _, omem, _ = stream("lists", O, order)
    r = R("text"); B = [make_task("text", world, r) for _ in range(2 * TASKS)]
    out["text", "BLIND"], _, _ = stream("text", B, order, 0, 0)
    out["text", "BLIND3X"], _, _ = stream("text", B, order, 0, 0, limit=3 * LIMIT)
    out["text", "FRESH"], _, _ = stream("text", B, order)
    mem = mem["FULL"]; bad = shuffled(mem, R("shuffle"))
    for name, start in (("TRANSFER", mem), ("SHUFFLED", bad), ("UNRELATED", omem)):
        out["text", name], _, logs["text", name] = stream("text", B, order, memory=start)
        out["text", name + "+DOUBT"], _, _ = stream("text", B, order, twin=True, memory=start)
    return out, logs
