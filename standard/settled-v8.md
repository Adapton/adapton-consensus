# v8 proposal · history checkpoints for settled frames

Part of the same proposed v8 update as [direct counts](counts-v8.md). Pending Core agreement. The current standard and its fixtures remain unchanged.

## Why history needs a little more information

An edge ID tells us which action survived. A node version tells us which entry the runtime installed. Neither identifies whether re-evaluation produced the same result. A printed value may be truncated, function-valued or language-specific. Comparing its display string is unsound.

In [Report 023](https://adapton.github.io/adapton-reports/023/#settled), the recursive QuickHull removal replaces nine versions among surviving sites. Five stored values change. A second OCaml run records equality without changing the JSON history. The goal for v8 is to supply that evidence in one history run. The [animation guide](https://github.com/Adapton/adapton-consensus/blob/main/standard/dcg-3d.md#animate-one-edit-at-a-time) describes the default presentation.

## Proposed history evidence

In history mode, record checkpoints for the initial completed demand and each completed edit demand. Store them beside events, with no synthetic execution events. One possible representation follows. The example shows a single comparison row from a larger table.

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

Window 3 separates reevaluation from a changed result. Window 6 separates two writes from a net change. These tests inspect the actual cell and both cached results in history mode. They establish the expected relations for this fixture only. They do not yet produce a general serialized checkpoint table.

## Agreement tests to add

1. Use the [mergeSort edit](https://adapton.github.io/adapton-reports/023/#merge) to distinguish a clean cached right sort, a re-evaluated producer whose F G chunk stays equal, and the changed C chunk. Include an untouched subtree.
2. Use [QuickHull removal and reinsertion](https://adapton.github.io/adapton-reports/023/#quickhull-play) to exercise detached and returning sites, additional signals during repair, a retained cleaned edge and a replacement between the same endpoints.
3. Include a long value with an unchanged printed prefix, a lazy child and two writes restoring the original value before demand. Verify the final comparison and that inspection does not force the child.
4. Compare normalized checkpoint relations and action classifications across Core implementations for matching traces. Validate complete event prefixes and output equivalence with observation enabled and disabled. Rendering remains optional.
