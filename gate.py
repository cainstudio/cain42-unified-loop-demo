"""Agent proposes -> policy decides -> gate enforces -> system executes -> evidence remembers.
A small teaching version. It is NOT the MCPGate product: one shared key in one process shows the rules, not real security."""
import hashlib, hmac, json
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"))
def sha(s): return hashlib.sha256(s.encode()).hexdigest()

class Refused(Exception): pass

class Evidence:
    """Append-only log. Every line holds the hash of the line before it."""
    def __init__(self): self.rows, self.head = [], "0" * 64
    def add(self, kind, body):
        r = {"n": len(self.rows), "prev": self.head, "kind": kind, "body": body}
        self.head = r["hash"] = sha(canon(r)); self.rows.append(r)

class Policy:
    """Decides. Anything not listed is denied."""
    def __init__(self, key, log, limits):
        self.key, self.log, self.limits, self.n = key, log, limits, 0
    def decide(self, action, args):
        why = None
        if action == "search":
            if args.get("limit", 1 << 60) > self.limits["search"]: why = "over the work limit"
        elif action == "remember":
            if not args.get("passed_hidden_check"): why = "result was not verified"
        elif action == "promote":
            if args.get("times_seen", 0) < self.limits["promote"]: why = "too little evidence"
        else: why = "action is not on the list"
        if why:
            self.log.add("DENY", {"action": action, "args": args, "why": why}); raise Refused(why)
        self.n += 1
        p = {"id": self.n, "action": action, "args": sha(canon(args)), "ends": self.n + 1}
        p["mac"] = hmac.new(self.key, canon(p).encode(), "sha256").hexdigest()
        self.log.add("ALLOW", {"action": action, "args": args, "permit": self.n}); return p

class Gate:
    """Enforces. Runs a tool only with a fresh, matching, unused permit."""
    def __init__(self, key, log): self.key, self.log, self.used, self.seen, self.tools = key, log, set(), 0, {}
    def _refuse(self, why): self.log.add("BLOCK", {"why": why}); raise Refused(why)
    def execute(self, action, args, permit):
        if not permit: self._refuse("no permit")
        p = {k: v for k, v in permit.items() if k != "mac"}
        if not hmac.compare_digest(hmac.new(self.key, canon(p).encode(), "sha256").hexdigest(), permit.get("mac", "")): self._refuse("forged or altered permit")
        if p["id"] in self.used: self._refuse("permit already used")
        if p["action"] != action: self._refuse("permit is for another action")
        if p["args"] != sha(canon(args)): self._refuse("arguments changed after approval")
        if self.seen >= p["ends"]: self._refuse("permit expired")
        if action not in self.tools: self._refuse("unknown tool")
        self.used.add(p["id"]); self.seen = max(self.seen, p["id"])
        out = self.tools[action](**args); self.log.add("DONE", {"permit": p["id"], "result": out["summary"]}); return out

def check_log(rows):
    """Re-checks an evidence log: unbroken chain, and nothing done without one earlier matching approval."""
    head, open_, bad = "0" * 64, set(), []
    for i, r in enumerate(rows):
        if r["n"] != i or r["prev"] != head: bad.append(f"line {i}: chain broken")
        if sha(canon({k: v for k, v in r.items() if k != "hash"})) != r["hash"]: bad.append(f"line {i}: contents changed")
        head = r["hash"]
        if r["kind"] == "ALLOW": open_.add(r["body"].get("permit"))
        if r["kind"] == "DONE":
            if r["body"].get("permit") in open_: open_.remove(r["body"]["permit"])
            else: bad.append(f"line {i}: done without approval")
    return bad
