"""See the whole loop work once. usage: python3 demo.py [SEED]   One seed is an illustration; the study is in results/."""
import sys, random, attacks
from domains import OPS, make_task, make_world
from loop import stream, GENS, TASKS
from gate import check_log
s = int(sys.argv[1]) if len(sys.argv) > 1 else 101; R = lambda n: random.Random(f"cain-loop/{s}/{n}")
order = OPS[:]; R("order").shuffle(order); world = make_world(R("world")); r = R("lists"); A = [make_task("lists", world, r) for _ in range(GENS * TASKS)]
r = R("text"); B = [make_task("text", world, r) for _ in range(2 * TASKS)]
print(f"CAIN-42 unified loop demo, seed {s}. AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.\n\nA task: find the steps that turn each input into its output.")
for x, y in list(zip(A[0]["x"], A[0]["y"]))[:2]: print("  ", list(x), "->", list(y))
def line(name, rows):
    g = [100 * sum(a for a, _, _ in rows[i:i + TASKS]) // TASKS for i in range(0, len(rows), TASKS)]; w = sum(b for _, b, _ in rows) / len(rows); t = 100 * sum(a for a, _, _ in rows) / len(rows)
    print(f"  {name:34s} {'#' * round(t / 4):25s} {t:5.1f}%   by generation {g}   {w:,.0f} operations per task", flush=True)
print("\n1. Same list tasks, same work limit. What does each part add?")
line("blind search (before)", stream("lists", A, order, 0, 0)[0]); line("+ learns which steps to try", stream("lists", A, order, 1, 0)[0]); line("+ invents reusable parts", stream("lists", A, order, 0, 1)[0])
rows, mem, log = stream("lists", A, order); line("whole loop (after)", rows); line("whole loop, memory wiped each gen.", stream("lists", A, order, 1, 1, 0)[0])
print("\n   Parts it invented:", ", ".join("+".join(c) for c in mem.chunks)); print("   Hidden habits in this world:", ", ".join("+".join(m) for m in world))
print("\n2. New domain: text it has never seen. Does list knowledge carry over?")
line("blind search", stream("text", B, order, 0, 0)[0]); line("whole loop, empty memory", stream("text", B, order)[0]); line("whole loop, memory from lists", stream("text", B, order, memory=mem)[0])
o = make_world(R("other")); r = R("otherlists"); om = stream("lists", [make_task("lists", o, r) for _ in range(GENS * TASKS)], order)[1]
line("memory from an unrelated world", stream("text", B, order, memory=om)[0]); line("same, but the memory is doubted", stream("text", B, order, twin=True, memory=om)[0])
print(f"\n3. Evidence: {len(log.rows)} chained records for the list run, {len(check_log(log.rows))} problems. The last three:")
for e in log.rows[-3:]: print("  ", e["kind"], str(e["body"])[:100], e["hash"][:12])
print("\n4. No authorization, no execution. Attempts to get round the gate:"); attacks.main()
print("\nLimits: made-up puzzles that share structure on purpose; known methods; no language model; a toy gate, not the MCPGate product.")
