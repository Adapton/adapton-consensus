# Standard v8 · history checkpoints for settled frames

Part of standard v8 alongside [direct counts](counts-v8.md). The three Core implementations preserve all existing execution histories.

## Why history needs a little more information

An edge ID tells us which action survived. A node version tells us which entry the runtime installed. Neither identifies whether re-evaluation produced the same result. A printed value may be truncated, function-valued or language-specific. Comparing its display string is unsound.

In [Report 023](https://adapton.github.io/adapton-reports/023/#settled), the recursive QuickHull removal replaces nine versions among surviving sites. Five stored values change. A second OCaml run records equality without changing the JSON history. Standard v8 supplies that evidence in one history run. The [animation guide](https://github.com/Adapton/adapton-consensus/blob/main/standard/dcg-3d.md#animate-one-edit-at-a-time) describes the default presentation.

## Proposed history evidence

In history mode, record checkpoints for the initial completed demand and each completed edit demand. Store them beside events, with no synthetic execution events. When requested the history gains a `checkpoints` array. The example shows a single comparison row from a larger table.

```json
{
  "eventCount": 816,
  "root": ["demand", "Now", "18"],
  "previousEventCount": 657,
  "comparisons": [
    {"before": ["solve-20-21", "Now", "196"],
     "after": ["solve-20-21", "Now", "380"],
     "kind": "result", "relation": "same"}
  ]
}
```

- Use a prefix length in events, since equal meta-times can contain several changes. Record the exact root version. Capture only after returning to the outer driver with empty force and repair stacks.
- Scope the previous checkpoint to the same run and output demand. Compare each visited site’s last stored cell value or cached result with the value at that checkpoint, including multiple intermediate writes. Include retained sites outside the root traversal when visited. A site can return after disconnection.
- Compare complete stored values using the runtime equality used for change propagation. Compare references by their stored identities. Preserve the earlier observation before mutation. Do not follow pointers into a newer graph, force lazy values, compare closure text or invoke a user computation. A changed thunk body can yield an equal result.
- Record the prior and current node versions. Use kind `cell` or `result`. For a comparable pair record `same` or `changed`. Distinguish `new`, `absent`, `unevaluated` and `unknown` from equality. A missing comparison on a visited comparable site is a validation error. Unknown evidence cannot certify a required equality test.
- Keep this work out of both performance modes. Counters are direct runtime increments. Capture adds no edges and does not perturb history events or measured counts.

## Derive the scene

Use node events and the endpoints of recorded actions to calculate visits. An edge removal alone visits its actor. Keep the outer caller separate. Record no visual status, coordinates or colors in the history. A completed frame compares with the preceding completed demand, including on undo.

For surviving actions distinguish an old ID that signaled and returned to alignment from an ID created during this edit. Check actual edge state transitions, including updates to completed force observations. New takes precedence if both occurred. Separate put and force IDs even when their drawing is contracted. Track changed reachability independently of allocation or value equality.

## First executable case

The [counter probe](counts-v8.md) also samples three named sites after each completed demand. Window 2 publishes an edit without demanding the output. Window 3 therefore compares with window 1. A dot means the version stayed fixed.

| Window | Input, parity, outer | New versions | Changed stored values |
|---|---|---|---|
| 1 | 0, 0, 0 | All initial | No predecessor |
| 3 | 2, 0, 0 | Input and parity | Input |
| 4 | 2, 0, 0 | · | None |
| 5 | 3, 1, 1 | All three | All three |
| 6 | 3, 1, 1 | Input | None |

Window 3 separates reevaluation from a changed result. Window 6 separates two writes from a net change. These tests inspect the actual cell and both cached results in history mode.
## Calling the exporter

Immediately after an outer force, call `Adapton.checkpoint t` in OCaml, `adapton_rs::checkpoint(&t)` in Rust or `Adapton.checkpoint name` in the Lean evaluator. Export the usual history. Lean callers use `State.history` since a derivation alone contains only execution records. A wrong root, duplicate checkpoint or open evaluation is invalid in history mode. A fresh run resets the baselines. A demand without capture does not replace a baseline.

Each checkpoint includes all named sites, even disconnected or untouched entries. Row order has no meaning. A missing version or predecessor is JSON null. An empty cache is unevaluated, including on initial allocation. The first result after an empty cache has unknown prior evidence. The current engines retain disconnected sites. Disconnection alone never means absent.

Values published to the engine must remain immutable. Replace values through the engine so that propagation and checkpoint equality see the same changes. Native engines keep references to previous immutable values and Lean retains the persistent graph. Budget for one baseline per distinct root and one row per site per capture. Use this for diagnostic histories only.

## Core agreement

After the normal Core builds, build `./checkpoints.exe` alongside the OCaml drivers and run `python3 tools/check_settled.py` from the repository root. The [checker](../tools/check_settled.py) runs each case twice per implementation. It compares unnormalized execution records, outputs and cumulative counts within each port with capture on and off. Across ports it compares normalized events, nodes and edges including status, exact checkpoints, visits, reachability and action identity, outputs and all ten counts. It finds demand ends from outer force events including any final edge update. These fixtures issue separate commands with distinct demand boundaries.

The [v8 fingerprints](checkpoints-v8.json) guard against coordinated drift. Use `--record` only for an intentional fixture revision after inspecting the plans. Recording still requires independent answers, semantic assertions and all three ports to agree.

These are bounded diagnostic graphs derived from Report 023. They exercise real force, cell, publication and repair operations in each engine. They do not reproduce the full performance benchmarks or require identical layouts to the report.

- [mergeSort](https://adapton.github.io/adapton-reports/023/#merge) sorts 23 keys with original position as a stable tie breaker. Change B from 2 to 6 and back. Each port merges recursively over a fixed split tree, then produces four key ranges. F G has a new version with equal contents, C changes, the right half is reused and its descendants are untouched. A fresh sort checks every output.
- [QuickHull](https://adapton.github.io/adapton-reports/023/#quickhull-play) uses the [24 integer points](quickhull-v8.csv) from [Report 023](https://github.com/Adapton/adapton-reports/blob/main/reports/023/points.csv). The generator uses exact signed areas to specialize fixed pivot choices and verifies point 6 is the sole candidate at 20–21. Each port reads its presence during execution, detaches the two subproblems on removal and reuses them on reinsertion. A publisher writes the hull before a reader demands its first vertex. This signals during repair, cleans a retained force and replaces a different force between the same endpoints. An independent monotone chain checks the entire clockwise sequence.
- The control changes the last of 129 values, restores a value through two writes before demand, alternates roots and repeats a clean demand. An unused thunk refers to a missing cell so any accidental evaluation fails.

### Additional regression for same-demand publication

The [Report 030 probe](https://adapton.github.io/adapton-reports/030/scale.html#schedule) motivates a second QuickHull case. The original pivot-6 trace keeps vertex 0 first, so its returned hull alone cannot detect a stale first-vertex read. The checker retains that trace and all released v8 fingerprints.

`QuickHullEndpoint` starts with the same 24 points, removes the leftmost point (ID 0), then restores it at its original coordinates. The generator specializes two QuickHull trees using exact signed areas. Each Core driver selects one by reading the presence cell. A single demand forces the publisher, then the reader. The publisher writes the entire clockwise hull into the named cell. The reader forces a separate thunk that reads the first ID from that cell. The root returns the hull followed by the reader’s singleton result.

| Demand | Hull length | Expected reader ID |
|---|---:|---:|
| Initial | 24 | 0 |
| Remove 0 | 23 | 18 |
| Restore 0 | 24 | 0 |

An independent monotone chain checks the hull. The leftmost active input determines the expected reader ID. A one-demand delay would return 0 on removal and 18 on restoration, even if both hulls were correct. The checkpoint checks both the publication and read paths, the selected branch and the changed results on each repair. Run the usual `python3 tools/check_settled.py` command. This additional cross-port check runs outside the frozen v8 fingerprints and outside the timing suite.
