# CAIN-42 unified loop demo
**See search, learning, invention, inheritance and transfer work as one loop, with every step authorized and recorded.**

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

```bash
git clone https://github.com/cainstudio/cain42-unified-loop-demo && cd cain42-unified-loop-demo
python3 demo.py 113   # watch one run (10 to 60 seconds; Python 3.10+, nothing to install)
./verify.sh           # recheck the 24-seed study
```
Seed 113 is the final seed closest to the average over all systems, not the best one. Try `demo.py 101` to see the loop fail: nothing gets solved, so there is nothing to learn from.

## What we found
| | Before: blind search | After: whole loop |
|---|---:|---:|
| New list puzzles solved, same work limit | 31.9% | **66.9%** |
| Operations used per puzzle | 2,295 | **963** |

- **Learning and inheritance work here.** Keeping memory across generations added 18.1 points over wiping it.
- **Knowledge carried over to a second domain.** On text puzzles, starting with memory from list puzzles solved 79.9%, against 53.9% starting empty. We built the two domains to share structure.
- **The whole did not beat its best part.** Adding invention to learning gave +0.7 points, far below the 3-point pass mark. Learning does nearly all the work.
- **Wrong memory does harm.** Memory from an unrelated world cut the score to 19.6%, below blind search.
- **Doubting the memory limits that harm.** Keeping a second memory of only its own finds raised 19.6% to 42.5%, and cost nothing when the inherited memory was good. It was still below starting empty (53.9%).

```mermaid
flowchart LR
  A["Agent proposes"] --> B{"Policy decides"} -->|permit| C["Gate enforces"] --> S["Search"] --> H["Check on hidden examples"]
  B -->|no| X["Refused and recorded"]
  H -->|right| M["Memory"] --> L["Learn the order"] --> S
  M --> I["Invent parts"] --> S
  M --> N["Next generation, next domain"]
  C --> E["Chained evidence log"]
```

## Planned tests
The [plan and code](PLAN.md) were [public](https://github.com/cainstudio/cain42-unified-loop-demo/commit/64371993ba06039749cfb0ec1031346d40bffa12) before the first of the 24 final seeds. Differences are in points, with 95% intervals.

| Test | Difference | Seeds up / down | Verdict |
|---|---|---|---|
| T1 Whole loop beats blind search | +35.0 [+27.0, +42.9] | 21 / 0 | **Supported** |
| T2a Whole loop beats learning alone | +0.7 [-3.3, +4.9] | 9 / 4 | **Not supported** |
| T2b Whole loop beats inventing alone | +16.0 [+8.4, +24.4] | 18 / 2 | **Supported** |
| T3 Keeping memory beats wiping it | +18.1 [+12.6, +24.0] | 21 / 0 | **Supported** |
| T4 Memory from lists helps on text | +26.0 [+16.9, +36.8] | 20 / 0 | **Supported** |
| T5 Doubt rescues wrong memory | +22.9 [+9.2, +37.1] | 17 / 5 | **Supported** |
| T6 Doubt costs under 5 points when memory is good | +0.4 [-2.2, +3.4] | 1 / 1 | **Supported** |

The plan said the whole beats its parts only if T2a **and** T2b pass. It does not. [All results](results/ANALYSIS.txt).

## Limits
- **Made-up puzzles that share hidden habits on purpose.** Where puzzles shared nothing, the loop solved 6.0 points fewer than blind search.
- **It can get stuck at the start.** On 3 of 24 seeds (101, 112 and 121) no list puzzle was ever solved, so the loop learned nothing and scored zero, like blind search.
- **Not transfer between real-world domains**, and not recursive self-improvement: the way it learns never changes.
- **Carried-over memory was not free.** Charging text for all the earlier list work raises its cost from 553 to 2,480 operations per puzzle, more than starting empty (1,477).
- **More work also helps.** Blind search with three times the limit solved 62.9% of text puzzles.
- Learning systems are told whether each answer was right on hidden examples. Blind search has no use for that.
- The methods are known ones. No novelty is claimed.
- The gate is a teaching version that runs inside one program. It is **not MCPGate** and gives no real security.
- One team and one AI model (Claude) wrote everything, including the checks. Nobody outside has repeated it.

## Check it
| Command | What it does |
|---|---|
| `./verify.sh` | Rechecks all 22,080 answers with separately written operations, reruns one seed, rebuilds every table, checks 48 evidence logs, and tries 12 attacks on the gate |
| `./verify.sh --full` | Reruns all 24 seeds (about 4 minutes of processor time) |
| `./tamper_test.sh` | Alters copies of the results in five ways and confirms each is caught |

`loop.py` is the loop, `gate.py` the permits and evidence, `domains.py` the puzzles. `dev/` holds both development rounds, including a fix that failed. Run details: [ENVIRONMENT.txt](ENVIRONMENT.txt).

Part of [CAIN-42](https://github.com/cainstudio), by FIRME AI CORPORATION.
