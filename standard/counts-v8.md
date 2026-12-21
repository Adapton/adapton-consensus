# Proposal for v8 · Direct repair counters

A caller can snapshot ten cumulative integers without retaining a history. Subtract two snapshots componentwise for a span, including work done in nested calls. An explicit statistics reset zeros all fields. Do not reset inside an open measurement. Snapshot and reset perform no graph operations.

| Mode | Counts | Full history | Edges from Here |
|---|---|---|---|
| Performance without counts | Off | Off | Omit |
| Performance with counts | Direct | Off | Omit |
| History | Direct | On | Keep |

Each port increments counters at the operation sites. No replay, event buffer or traversal of retained history is required. Preserve the first six fields in order, puts, gets, forces, misses, reevaluations and reuses. Retain the v7 six-entry timeEnd serialization during migration. Expose the new vector via a separate snapshot API. A miss evaluates a body without a cached result. A reevaluation executes a body after failed repair. Report their sum as bodies executed. Nested repair can demand cached children internally, so the three outcomes need not sum to public forces.

## Four appended fields

Exclude edges whose source is Here from these four counts in every mode. A caller still pays for its explicit put, get or force in the original counters.

1. **edge_signals** increments when the engine explicitly marks a live dependency signaled. Count propagated signals too. Merely encountering an already signaled edge does not count.
2. **edge_alignments** increments when a repair explicitly accepts a previously signaled dependency. A nested force may have already cleared its flag. Count the decision once. Removing an edge or silently resetting its flag is not an alignment.
3. **aligned_repairs** increments once per completed repair that retains the cached thunk result without rerunning its body. A clean cache hit performs no repair.
4. **repair_checks** increments on each attempt to validate a live signaled edge, before checking the action. Include failed attempts and repeated visits. Skip clean trace entries.

Report the publication and subsequent demand separately. A demand can itself publish cells and signal further readers. Snapshots need constant space in the number of graph operations. Wall time and allocation remain outside agreement.

## Minimal cross-port probe

Start empty. Measure the following six windows consecutively. Snapshot and reset counts between windows. Keep the same graph. Use distinct names for x, parity and outer. No extra reads or demands between windows.

1. Put x = 0. Put parity as a thunk reading x modulo 2. Put outer as a thunk forcing parity. Force outer and expect 0.
2. Put x = 2.
3. Force outer and expect 0. The child reruns. Its result still agrees with the parent’s observation.
4. Force outer and expect 0 again.
5. Put x = 3 and force outer. Expect 1.
6. Put x = 4 then x = 3 before forcing outer. Expect 1. Both repairs align.

[Expected rows](counts-v8.txt) are in window order. Compare with the counted performance snapshots and independently with history mode snapshots. Confirm that both performance modes retain no history and that uncounted performance yields six zero vectors after reset. Check outputs in every mode. The probe uses the agreed integer parity operation on nonnegative inputs.

## Additional diagnostics under consideration

Reader entries inspected during propagation expose fan-out and stale storage. Clean trace entries skipped measure scanning. Separate cold allocations from replacement of existing names. Track peak live readers and edges for space experiments. Keep physical scans and storage statistics local until semantics are portable. Application counters such as queue pops and trie paths belong beside these measurements.

## Adoption

This is a proposed interface and probe. Keep v7 fixtures and VERSION intact until OCaml, Rust and Lean reproduce the probe and existing workloads. The proposal pins three test implementations. OCaml runs `dune exec test/counts_v8.exe` and prints the rows. Rust runs `cargo test --test counts_v8`. Lean checks `AdaptonLean.Tests.CountsV8` at build time. Each checks all ten fields against these six rows, plus a zero vector in timing mode. [Report 020](https://adapton.github.io/adapton-reports/020/#costs) gives a motivating example.
