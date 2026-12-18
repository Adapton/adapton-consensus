# Version 6 · General chunking in two dimensions

This suite extends [the scope experiment](../SCOPE.md) with the two independent choices in [Report 010](https://adapton.github.io/adapton-reports/010/#cumulative). The eight manifest histories include the bespoke scope control. A separate grid adds 155 histories, each checked on every full Core run. Timing, crossover position and memory usage are outside conformance.

## Inputs and cuts

Use the eleven six-slot source states of `typecheck-scope` in order. Keep a single live checker per configuration. Patch all changed slots in increasing order, then demand once. Vacancies retain their positions. Evaluate all nine pairs of K and B in {0, 1, 2}. Both labels use base-2 exponents.

* **K** controls AST traversal. Slot zero starts a chunk. For the other slots, cut before a slot when its stable whole level reaches K. Supply levels [3, 0, 1, 0, 2, 0] as fixture inputs so every language uses the same boundaries. K0 starts at 0,1,2,3,4,5. K1 starts at 0,2,4. K2 starts at 0,4. In a randomized sweep the target length is 2^K. Never impose a length cap.
* **B** controls trie granularity. Use a fixed universe of four possible spellings with routing bits x=00, y=01, z=10, u=11. Consume the first D = 2 − B bits. B0 separates all keys, B1 pairs x with y and z with u, and B2 places all keys in one leaf. Each leaf covers 2^B possible spellings. Actual live occupancy varies as bindings disappear and return. Full spelling distinguishes colliding keys.

These deliberately small inputs fix the levels and routes instead of relying on host hashes. They exercise the two choices independently. The larger Report 010 sweeps retain their original symbol hashes and timings.

## What a general driver does

Carry a trie of spelling to (binder ID, type) across chunk boundaries. Look up a use before publishing its definition. Consult local writes first, including a write earlier in the same chunk. Cache input nodes by path for one execution. Record dependencies on failed lookups. Flush each modified path once at exit. Discard the private cache on repair and establish reads again. Preserve intermediate observations even if the last binding hides an earlier one. Keep the direct slot plan as a separate control.

For each demand emit the [four integers per slot](../SCOPE.md) for all six slots, including vacancies. The matrix covers 99 observations. The standalone [model checker](../tools/check_general.py) can also validate a JSON array of records with integer fields `k`, `b`, `demand` and an array `slots`, in increasing K, B and demand order. The engine tests below check histories as well as observations.

## Report workloads

Use 64 definitions, alternating literals and consumers. The controls below refer to settings in [Report 010](https://adapton.github.io/adapton-reports/010/) and [Report 011](https://adapton.github.io/adapton-reports/011/). We bound the inputs and omit repeated timing trials. The earlier Fine, capped and bespoke algorithms are performance controls. The grid runs one general algorithm at each setting.

* **32 leaf settings.** Small and large bodies cross K in {0, 2, 4, 6} with B in {1, 3, 5, 6}. Depth is 6 − B.
* **108 depth settings.** For large, shadow and scope take the union of two products. The first crosses K in {0, 3, 5, 7, 9} with D in {0, 3, 5, 7, 9, 11}. The second crosses K in {0, 3, 6} with D in {0, 3, 6, 9}. Shared configurations run once.
* **Six earlier K settings.** Small and large use K in {0, 2, 4} at depth 5. Apply the three edits to pair 0, 16 and 31 in turn.

For leaf and depth settings apply ten edit triples at pair (7919 × group + 17) modulo 32, starting with group zero. Replace the literal by an integer addition, change it to a float, then restore it. In scope the first edit hides the name instead. Shadow and scope reuse eight names. Large keeps all six conditional terms. Each demand returns every definition’s type code times 100 plus its error count.

The low bits of SipHash-1-3 route names. Use the usual stable definition levels except at slots 16, 32 and 48 where the fixture supplies 6, 9 and 7. This keeps the three high thresholds distinct on a short input. The six-slot identity test retains its own routes and levels.

## Comparing histories

[The compiler](../tools/grid.py) specializes the known syntax and routing paths to a straight-line program for each chunk. The inputs contain instructions, never recorded outputs or expected events. The engine executes the reads, type arithmetic, binding selection, path writes, forces and repairs. The compiler shares reads in a chunk and emits writes at exit. The oracle walks the original expressions independently. Agreement checks execution of this prescribed program and leaves other checker implementations free to use different algorithms.

A line beginning with I initializes the persistent trie. A numeric line installs a chunk thunk under its starting slot. The second field names the return register. The remaining instructions each append one register, numbered from zero. N takes a natural literal, P pairs two registers, F and S project, A adds, and C selects the third or fourth operand according to equality of the first two. R forms a pointer to a name, G reads a pointer and W puts a register under a name and returns its pointer. D forces the listed chunk IDs in order and concatenates their outputs. Every test starts a new graph and retains it through the last demand.

The checker compares the lengths and SHA-256 of the compact JSON encoding of the normalized events, nodes and edges in that order, **including edge status**. The program and raw histories are regenerated on demand. The digest keeps the checked-in fixture small. Run `python3 tools/check_grid.py --help` for individual drivers. Recording replacements requires all three engines to agree and all outputs to match the oracle.

## N-ary hash tries

Proposed extension for the next standard. [Report 017](https://adapton.github.io/adapton-reports/017/#continuum) finds that wide branches reduce path work on long dependency chains but can increase repair after scattered renames. Keep width independent of both AST chunk level K and total route length D. Binary routing is the default.

* At a branch with d consumed bits choose a width w ≥ 1, clipped to D − d. One node selects among 2^w slots using the next w route bits in their existing order. A final partial digit uses only the remaining bits. D = 0 gives one leaf. Match the full spelling within a leaf.
* Use a fixed width, or choose the smallest w in 1…6 with population ≤ 8^w, saturating at 6. Global population counts initial definition slots. Local population counts distinct routed spellings below the prefix in the fixture’s static key domain, including spellings introduced later. Freeze the plan before the first demand. The performance study uses initial keys for its local estimate. Neither policy requires a rescan during repair.
* Name cells by site and the entire consumed bit prefix. A branch contains a balanced tuple of child handles in route order, zero before one, with zero for empty slots. Pair construction and projections within a digit are pure. Read the branch once per execution via the path cache. Flush modified children in route order before publishing the parent. No DCG cells occur inside a digit. Preserve the existing handling of pending writes, absence and shadowing.

Run `python3 tools/check_grid.py --fanout` with the usual driver arguments. The two identity histories use K0 and K2 with D2 and width 2. Large and scope each use K2 D6 with widths 2, 3, 6 and both size policies. The global choice intentionally reproduces width 2 at 64 slots. The [fingerprints](fanout.json) cover 12 histories and 332 demands per engine. Require fresh answers and agreement across engines **within each layout**. Changing layout can change the DCG history. The shared compiler exercises engine operations without prescribing a native trie representation or timing threshold.
