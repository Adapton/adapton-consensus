# Capture-free renaming in the toy checker

Can the type checker still read a binding directly when its name changes? Yes, for this workload. Each immutable, zero-based slot has a loop destination independent of the spelling of its binder. A source occurrence records its spelling and refers to an earlier slot. The graph reads that slot and checks the spelling. The experiment requires unique binders in a fixed order. Shadowing, capture, insertion and deletion would require a resolution check that can change the target of a reference.

## Input and edit contract

The [shared generator and oracle](tools/rename_ref.py) use the seed in experiments.json. Each draw updates the unsigned 32-bit state to (1664525 × state + 1013904223) modulo 2³². A draw below m returns the high 32 bits of state × m. The first term is a literal, the second an addition. Later terms are literals on a zero draw below four. Each literal is 1.5 on a zero draw below three and integer zero otherwise. Addition independently chooses each operand uniformly among earlier slots. The same slot may occur twice. Random targets are drawn with replacement from the sorted set of referenced slots. The generator transmits only the original program and target slots.

Terms are comma-separated. I and F are literals, and a.b adds the variables bound by slots a and b. Initially slot j binds x(j+1). Rename number t, starting at one, replaces the target’s current name everywhere with x(n+t), a fresh spelling. The user-visible names are represented by their numeric suffixes. Renames compose on the edited program.

| Case | Seed | Definitions | K | Target slots |
| --- | ---: | ---: | ---: | --- |
| typecheck-rename-8 | 27 | 8 | 0 | 3, 0, 3, 1, 0 |
| typecheck-rename-17 | 2026 | 17 | 2 | 3, 5, 7, 10, 8 |

The first fixture revisits already renamed binders and changes both operands of a single sum. The second exercises chunked replacement and definitions with multiple users. The two cases extend the standard without modifying the existing five histories.

## Demand and verification

1. Create a loop named rename with symbols slot0, slot1, … and initial result (0, 0). Each step memoizes its right-hand side under the slot symbol tagged check. A literal returns 0 or 100. Addition reads both operand destinations, left first, even for identical operands. It returns Int with one error per Float operand. The destination holds the current spelling and the usual 100 × type + errors.
2. After building the loop, run it and read every destination in order. For each rename, rewrite the binder and both operands of every affected expression. Call loop replacement once per changed definition in increasing slot order, then demand the root once. No observer sees an intermediate rename.
3. Emit a flat row of four numbers per definition in order. These are the binder spelling, left spelling, right spelling and static code. Literal operand spellings are zero. The checker compares each row to a fresh rendering from immutable binding edges, checked from scratch by resolving spellings in a plain environment. A rename that accidentally leaves the original source untouched would pass a type-only test. The spelling fields reject it.

The [Lean driver](https://github.com/Adapton/adapton-lean/blob/main/experiments/Rename.lean) uses the pinned Core evaluator through Lake. The refactor itself runs in the host language, as with other input edits. Memoization, dependency reads, replacement, repair and observation execute in the calculus. The native drivers add a rename command to their typecheck binaries. All three run from the consensus checkout using the pinned implementations.

## Reproduce

After building the three Core implementations as in the README, run the following commands from the repository root.

```sh
python3 tools/run.py --standard --out out/v5 \
  --ocaml impl/adapton-ml/_build/default/experiments/consensus.exe \
  --rust impl/adapton-rs/experiments/target/release/consensus \
  --lean impl/adapton-lean/.lake/build/bin/adapton-lean
python3 tools/bench_rename.py > out/rename.csv
```

The [published samples](tools/rename.csv) cover 100, 400, 1,000 and 5,000 definitions, seeds 27, 2026 and 98765, K = 0, 2, 4, and nine edits per case. Edit zero records the initial build. The graph timer covers the batched replacements and demand. The rewrite timer includes a linear search for occurrences. The fresh timer checks the rewritten definitions with a new hash table. Full observation, output formatting and the independent oracle run outside the timers. Every edit checks the number of executed memo bodies against the number of distinct client definitions. The binder’s own right-hand side stays unchanged. Benchmarks used OCaml native and Rust release builds on a shared host. The matching trial is the unit of comparison. These are latency measurements, not a session break-even estimate.
