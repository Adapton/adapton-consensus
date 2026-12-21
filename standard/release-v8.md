# Adapton standard v8

December 21, 2026 · [Consensus #45](https://github.com/Adapton/adapton-consensus/pull/45)

Version 8 lets you measure repair work without recording a full history. When you do record a history, you can now tell whether a recomputed result changed, even if the engine gave the node a new version.

## Measuring an edit

Choose timing alone, performance with counts, or history. With counts enabled, take snapshots before publication, after publication and after demand. Subtract adjacent snapshots to separate the cost of publishing an edit from the cost of satisfying demand.

The [ten counters](https://github.com/Adapton/adapton-consensus/blob/v8/standard/counts-v8.md) retain the original six positions and append edge signals, edge alignments, aligned repairs and repair checks. The existing six-field `timeEnd` record stays compatible.

## Inspecting a completed demand

Request a [checkpoint](https://github.com/Adapton/adapton-consensus/blob/v8/standard/settled-v8.md) immediately after the outer force returns. Each root compares immutable stored values with its own previous checkpoint. The optional table records the exact event prefix, root, node versions and value relations. Existing history consumers can keep using events, nodes and edges unchanged. Neither performance mode retains checkpoint data.

In mergeSort, the F G chunk gets a new version while its contents stay equal. In QuickHull, removing point 6 disconnects two subproblems. Reinsertion makes them reachable again. These bounded examples check the distinction between value changes, reachability and edge identity.

## Compatibility and verification

All three Core implementations passed the six-window counter probe, the 12 checkpoint demands including an alternating-root control, the eight existing experiments and 167 grid histories covering 4,831 demands per port. Checkpoint capture preserved outputs, direct counts and execution records. Secondary implementations can continue to use v7 while adopting the additional checks.

| Core implementation | Merged revision |
|---|---|
| OCaml | [`8809e7b25f`](https://github.com/Adapton/adapton-ml/commit/8809e7b25f299b7137b112d64087be497c747b6b) |
| Rust | [`d27e7329a4`](https://github.com/Adapton/adapton-rs/commit/d27e7329a4070b7d927a92b90754d6b7b807b608) |
| Lean 4 | [`79c1d6cecf`](https://github.com/Adapton/adapton-lean/commit/79c1d6cecf91a7043aed19ba9a01d32ea15de7ca) |
