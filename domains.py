"""Two task domains that share the NAMES of 14 operations but no code or data type.
lists: tuples of whole numbers 0-49.   text: strings of lower-case letters."""
CAP = 24  # longest value any operation may return
OPS = ["reverse", "sort", "unique", "droptop", "dropend", "half", "rotate", "repeat",
       "swap", "next", "jump", "odd", "mirror", "firstlast"]
COST = {o: 1 for o in OPS}

def _uniq(x): return tuple(dict.fromkeys(x))
def _swap(x):
    y = list(x)
    for i in range(0, len(y) - 1, 2): y[i], y[i + 1] = y[i + 1], y[i]
    return tuple(y)
LISTS = {
    "reverse": lambda x: x[::-1], "sort": lambda x: tuple(sorted(x)), "unique": _uniq,
    "droptop": lambda x: x[1:], "dropend": lambda x: x[:-1], "half": lambda x: x[:(len(x) + 1) // 2],
    "rotate": lambda x: x[1:] + x[:1], "repeat": lambda x: (x + x)[:CAP], "swap": _swap,
    "next": lambda x: tuple((v + 1) % 50 for v in x), "jump": lambda x: tuple((v * 3) % 50 for v in x),
    "odd": lambda x: x[::2], "mirror": lambda x: (x + x[::-1])[:CAP],
    "firstlast": lambda x: x[:1] + x[-1:]}

_A = "abcdefghijklmnopqrstuvwxyz"
_NEXT, _JUMP = str.maketrans(_A, _A[1:] + "a"), str.maketrans(_A, _A[13:] + _A[:13])
TEXT = {
    "reverse": lambda s: s[::-1], "sort": lambda s: "".join(sorted(s)), "unique": lambda s: "".join(dict.fromkeys(s)),
    "droptop": lambda s: s[1:], "dropend": lambda s: s[:-1], "half": lambda s: s[:(len(s) + 1) // 2],
    "rotate": lambda s: s[1:] + s[:1], "repeat": lambda s: (s + s)[:CAP],
    "swap": lambda s: "".join(s[i:i + 2][::-1] for i in range(0, len(s), 2)),
    "next": lambda s: s.translate(_NEXT), "jump": lambda s: s.translate(_JUMP),
    "odd": lambda s: s[::2], "mirror": lambda s: (s + s[::-1])[:CAP], "firstlast": lambda s: s[:1] + s[-1:]}
DOMAINS = {"lists": LISTS, "text": TEXT}

def sample(domain, rng):
    n = rng.randint(5, 9)
    return tuple(rng.randrange(50) for _ in range(n)) if domain == "lists" else "".join(rng.choice(_A) for _ in range(n))

def run(domain, program, x):
    for o in program: x = DOMAINS[domain][o](x)
    return x

def make_world(rng, shared=True):
    """A shared world hides 4 two-step habits. Tasks are built from two of them. A flat world hides none."""
    if not shared: return None
    out = []
    while len(out) < 4:
        m = tuple(rng.sample(OPS, 2))
        if m not in out: out.append(m)
    return out

def make_task(domain, world, rng):
    """4 shown examples and 8 hidden ones. Tasks that one or two steps can already solve are thrown away."""
    while True:
        prog = sum(rng.sample(world, 2), ()) if world else tuple(rng.choice(OPS) for _ in range(4))
        xs = tuple(sample(domain, rng) for _ in range(12)); ys = tuple(run(domain, prog, x) for x in xs)
        if any(len(y) < 2 for y in ys) or len(set(ys)) < 8: continue
        F = DOMAINS[domain]; a, b = xs[:4], ys[:4]; ok = a != b
        for o in OPS:
            if not ok: break
            s = tuple(F[o](v) for v in a)
            if s == b or any(tuple(F[q](v) for v in s) == b for q in OPS): ok = False
        if ok: return {"domain": domain, "x": a, "y": b, "hx": xs[4:], "hy": ys[4:]}
