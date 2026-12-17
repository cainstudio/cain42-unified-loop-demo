# Plan: does the whole loop beat its parts?
Written and published before any final seed was run. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

**What this is.** A small demonstration of one connected loop: search, check, remember, learn, invent, inherit, carry over, with every step authorized and recorded. The puzzles are made up, the methods are known ones, and the two domains share structure because we built them that way. Whatever it shows, it is not evidence of general intelligence, of recursive self-improvement or of transfer between real-world domains.

**Final seeds:** 101 to 124 (24). Development used seeds 1 to 10 only; both rounds are in `dev/`.
**Work limit:** 3,000 single operations per task for every system, except BLIND3X, which gets 9,000.
**Tasks:** lists, 80 in four generations of 20; text, 40; "flat" lists with no shared structure, 80.

| System | What it does |
|---|---|
| BLIND | Searches, never learns |
| LEARN | Learns from its own solved tasks which steps tend to follow each other |
| INVENT | Turns step pairs seen in 3 solved tasks into new parts |
| FULL | Both, and keeps everything across generations |
| FORGET | FULL, but memory is wiped at the start of each generation |
| FRESH, TRANSFER | FULL on text, starting empty or with FULL's memory from lists |
| SHUFFLED, UNRELATED | Controls: the same memory with step names scrambled; memory from a different world |
| +DOUBT | Keeps a second memory of only its own finds. Whichever memory solved the last hard task gets two thirds of the work; the other gets the rest |

## Planned tests
Difference in share of tasks solved, paired by seed. One-sided sign-flip test, Holm correction over all seven, and a 95% bootstrap interval. Supported = corrected p below 0.05, interval above zero, **and** the difference reaches the pass mark.

| Test | Pass mark | We expect |
|---|---|---|
| T1 FULL beats BLIND on lists | 5 points | Pass |
| T2a FULL beats LEARN | 3 points | **Unsure:** exactly +3.0 in development |
| T2b FULL beats INVENT | 3 points | Pass |
| T3 FULL beats FORGET | 5 points | Pass |
| T4 TRANSFER beats FRESH on text | 5 points | Pass |
| T5 UNRELATED+DOUBT beats UNRELATED | 5 points | Pass |
| T6 TRANSFER+DOUBT is less than 5 points below TRANSFER | interval above -5 | Pass |

The whole beats its parts only if **both** T2a and T2b pass.

## Known weak points, stated now
- Learning systems are told whether each answer was right on hidden examples. BLIND has no use for that information.
- TRANSFER's memory cost earlier work on lists. We will also report the result with that work charged.
- All code, controls and attacks come from one team and one AI model (Claude). Operations are counted, not seconds.
- An earlier fix for wrong memory (half the work kept blind) failed in development and was dropped: `dev/loop_v1_half_split.py`.
