# Proposed v6 experiment · General chunking in two dimensions

This candidate extends [the scope experiment](../SCOPE.md) with the two independent choices in [Report 010](https://adapton.github.io/adapton-consensus/reports/010/#grid). It specifies observations and a small reproducible workload. The eight existing histories remain the history suite. A new history requires agreement by OCaml, Rust and Lean for the same configuration.

## Inputs and cuts

Use the eleven six-slot source states of `typecheck-scope` in order. Keep a single live checker per configuration. Patch all changed slots in increasing order, then demand once. Vacancies retain their positions. Evaluate all nine pairs of K and B in {0, 1, 2}. Both labels use base-2 exponents.

* **K** controls AST traversal. Slot zero starts a chunk. For the other slots, cut before a slot when its stable whole level reaches K. Supply levels [3, 0, 1, 0, 2, 0] as fixture inputs so every language uses the same boundaries. K0 starts at 0,1,2,3,4,5. K1 starts at 0,2,4. K2 starts at 0,4. In a randomized sweep the target length is 2^K. Never impose a length cap.
* **B** controls trie granularity. Use a fixed universe of four possible spellings with routing bits x=00, y=01, z=10, u=11. Consume the first D = 2 − B bits. B0 separates all keys, B1 pairs x with y and z with u, and B2 places all keys in one leaf. Each leaf covers 2^B possible spellings. Actual live occupancy varies as bindings disappear and return. Full spelling distinguishes colliding keys.

These deliberately small inputs fix the levels and routes instead of relying on host hashes. They exercise the two choices independently. The larger Report 010 sweeps retain their original symbol hashes and timings.

## What a general driver does

Carry a trie of spelling to (binder ID, type) across chunk boundaries. Look up a use before publishing its definition. Consult local writes first, including a write earlier in the same chunk. Cache input nodes by path for one execution. Record dependencies on failed lookups. Flush each modified path once at exit. Discard the private cache on repair and establish reads again. Preserve intermediate observations even if the last binding hides an earlier one. Keep the direct slot plan as a separate control.

For each demand emit the [four integers per slot](../SCOPE.md) for all six slots, including vacancies. Output one JSON array of records in increasing K, then B, then zero-based demand order. Each record has exactly the fields `k`, `b`, `demand` and `slots`. Run `python3 tools/check_general.py port.json` to compare all 99 records. Run without arguments to exercise the reference model.

An implementation must expose the change from A to B on both reads in Y even when the type stays Int. Compare a type-only projection separately if desired. A matching output does not certify cache discipline, reuse or graph history. Inspect traces for duplicate gets within one chunk execution, early writes, repeated writes to the same path and missing dependencies after repair. Report these separately until the Core traces agree.
