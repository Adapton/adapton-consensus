# adapton-consensus

**Standard v8** adds direct repair counters and optional settled checkpoints. [Release notes](standard/release-v8.md) · [Agreement tests](standard/settled-v8.md#core-agreement)

**Do the implementations of Adapton agree?** Each port runs the same experiments and records
what happened. We compare the outputs and computation histories. No implementation serves as the reference.

Every **Core** member must reproduce a proposed change before adoption. **Secondary** members
advance independently. Check the [member registry](members.json) for each port’s adopted standard,
the [workflow](WORKFLOW.md) for how to propose a change and the [history](HISTORY.md) for past decisions.

| Member | Language | Group |
|---|---|---|
| [adapton-ml](https://github.com/Adapton/adapton-ml) | OCaml | Core |
| [adapton-rs](https://github.com/Adapton/adapton-rs) | Rust | Core |
| [adapton-lean](https://github.com/Adapton/adapton-lean) | Lean 4 | Core |
| [Fumola](https://github.com/Adapton/fumola) | Fumola (interpreter in Rust) | Secondary |
| [adapton-hs](https://github.com/Adapton/adapton-hs) | Haskell | Secondary |
| [adapton-rkt](https://github.com/Adapton/adapton-rkt) | Racket | Secondary |
| [adapton-mo](https://github.com/Adapton/adapton-mo) | Motoko | Secondary |
| [adapton-ts](https://github.com/Adapton/adapton-ts) | TypeScript | Secondary |
| [adapton-py](https://github.com/Adapton/adapton-py) | Python | Secondary |
| [adapton-scala](https://github.com/Adapton/adapton-scala) | Scala | Secondary |
| [adapton-swift](https://github.com/Adapton/adapton-swift) | Swift | Secondary |
| [adapton-jl](https://github.com/Adapton/adapton-jl) | Julia | Secondary |
| [adapton-ex](https://github.com/Adapton/adapton-ex) | Elixir | Secondary |

Lean 4 formalizes Adapton’s graphical semantics. Its executable evaluator produces histories for programs in
its core calculus. Fumola is a language whose execution model is Adapton.

Each keeps a **history** in its history mode: every event, every node version and every edge, in the order they
happened, with Fumola's identities (node ids `(space, time, meta-time)`, edge ids from 1001, and a meta-time that ticks
at each put, poke, get, force, end of an evaluation and re-evaluation). Each writes it in the JSON of Fumola's
`IntoJSON` (`{ "events": [...], "nodes": [...], "edges": [...] }`). **Agreement** means the same items, in the same
order, with the same identities and shapes. The checker ignores the printed representations of values, bodies and projections, and omits edge status in the historical manifest fixtures. The grid fingerprints include edge status.
It checks experiment outputs separately against from-scratch results.

## Adapton implementation notes

[Browse the report index](https://adapton.github.io/adapton-reports/) · [Related work by year](https://github.com/Adapton/adapton-reports/blob/main/related-work/README.md)

## What makes a polished example?

Before running or reusing a benchmark, consult the [experiment design guide and workload cards](EXPERIMENTS.md).

Judge a specific workload, port, chunking policy and demand together. [Report 022](https://adapton.github.io/adapton-reports/022/) tracks the evidence, exceptions and next experiments. These are performance goals for examples. Agreement on the standard remains a separate correctness question.

**An early crossover is the first priority for a well-polished example.** Aim to beat plain from-scratch execution after **one edit**, ideally in **fewer than 10 edits**. An example that takes dozens of edits to pull ahead is **not well polished**, even if it eventually delivers a large speedup.

Charge each client for its first complete answer at edit zero. After every edit, compare the cumulative cost of all fresh executions with the incremental build plus all edits, signaling, repairs and demands so far. Report the first strict lead and the first edit from which the lead lasts through the measured sequence. Use that sustained crossover for the rating. Mark an initial lead at zero, and report “no crossover observed” if the incremental client finishes tied or behind. State the baseline, trace length and any variation across seeds.

Report [both speedups](EXPERIMENTS.md#speedup-and-crossover). **Per-edit speedup** divides the median fresh edit time by the median incremental repair time, excluding the first answer. **Cumulative speedup** divides total fresh time by total incremental time through a stated edit, including the first answer. The former describes a typical update. The latter shows whether savings have repaid startup and determines crossover. Grade each language independently against its own native fresh client.

- **Whole benchmark.** Only rate an end-to-end client with a single named input edit and one stable demand root for the complete requested answer. Track active components separately. Archive components of retired designs with their original clients. See the [role audit](EXPERIMENTS.md#classify-the-client-first).
- **Chunking throughout.** Chunk the input, intermediate trees and streams, and output using local symbol levels. Inspect the realized structure at every stage. A chunked producer with an unchunked source or result still needs work.
- **Low initial overhead.** On sufficiently chunked inputs, the first complete incremental answer costs **less than 10×** the equivalent plain computation, ideally **5× or less**. Include graph construction. Explain chunk boundaries, sweep local symbol levels and report observed sizes.
- **Growing cumulative benefit.** Run both programs through the same actual edit sequence. Divide cumulative plain time by cumulative incremental time at several prefixes. Look for a sustained advantage that grows as edits accumulate, allowing local fluctuations.
- **Explainable inputs.** Specify the distribution, sizes, seeds, edit probabilities, demand and tie rules. Include the effect of output size. Our usual scale labels are small (10K), medium-small (50K), medium (100K) and large (1M). Identify the subset tested and why.
- **Constant-time interface.** Selecting and submitting a random edit and requesting the cached result each take O(1) work. Include all signaling and repair in the measured interval from edit through re-demand. Account separately for materializing or checking the answer. Disclose any copying, traversal or restricted edit model.
- **Predictable repair.** Count work directly per edit. Compare typical, tail and worst cases for signals, checks, evaluations, misses and other relevant work. Inspect outliers against the change in output and the work inside chunks. Explain unavoidable costs and keep any unresolved limitation visible.

Collect viability timings first with counts and history disabled. Use a separate counted replay without retaining histories, a separate output check including large cases, and small deterministic DCG history comparisons. Compare equivalent results and disclose differences between the plain baseline and the incremental client.

## Illustrating a DCG

The standard includes an [optional visual language for agents and implementors](standard/README.md#drawing-a-demanded-computation-graph). It covers node shapes, action arrows, signaling and repair. See [Rendering a DCG in 3D](standard/dcg-3d.md) for layered layouts, inspecting actual dependencies and replaying edits. Illustrations have no effect on conformance.

## The experiments

<!-- experiment-index -->

**8 manifest histories**

| Example | Fixtures | What changes |
|---|---|---|
| Type checking | [`typecheck`](standard/typecheck.json) | Replace an expression, change its type and restore it. Check dependent errors through projected hash-trie reads. |
| Renaming | [`typecheck-rename-8`](standard/typecheck-rename-8.json), [`typecheck-rename-17`](standard/typecheck-rename-17.json) | Rename a binder and all of its uses before one demand. |
| Scope | [`typecheck-scope`](standard/typecheck-scope.json) | Track binding identity as definitions move, shadow one another and disappear. |
| List and tree conversion | [`listtree-list`](standard/listtree-list.json), [`listtree-tree`](standard/listtree-tree.json) | Edit either representation and demand the output tree. |
| Merge sort | [`mergesort-list`](standard/mergesort-list.json), [`mergesort-tree`](standard/mergesort-tree.json) | Compare sorted output after edits to the list or tree. |

**Additional agreement checks**

- [Type checking across trie layouts](standard/general-chunking.md) covers 155 binary and 12 n-ary histories, totaling 4,831 demands. The grid varies both definition chunks and trie layout.
- [Direct repair counters](standard/counts-v8.md) check 6 windows in three modes.
- [Settled checkpoints](standard/settled-v8.md#core-agreement) cover 12 demands. QuickHull removes and restores point 6 (3 demands), mergeSort changes and restores a key (3), and the control alternates roots (6). QuickHull uses a bounded pivot plan here. The full performance study lives in [Report 023](https://adapton.github.io/adapton-reports/023/).

<!-- /experiment-index -->

### How the experiments work

The [manifest](experiments.json) describes the experiments. For each one, the [standard](standard/)
records the history, the boundaries of timed spans and the operation counts within each span.
Implementations must agree on the order of events and the work recorded in each span.

**`typecheck-scope`** checks [binding identity across scope changes](SCOPE.md).
Insert a same-type shadow, move it, retype it, then delete and restore bindings.
The oracle checks each use even when the type stays the same. The [general chunking suite](standard/general-chunking.md) checks a bounded selection of workloads from Reports 010 and 011 across chunk sizes and trie layouts. Wall-clock time does not affect agreement.

**`typecheck-rename-8` and `typecheck-rename-17`** run [seeded refactorings](RENAME.md) with stable slots.
Each edit replaces a binder and all its uses before one demand. The oracle checks the rewritten program and its statics.
[Report 002](https://adapton.github.io/adapton-reports/002/#rename) gives the larger performance runs.

**`typecheck`**: a toy version of Hazel report 98's type-checking experiment. A program of top-level definitions (in a
small language of integers, floats, variables, arithmetic, a comparison and `if`) has its statics kept up to date as
one definition at a time is edited: replaced by a term of the same type, by a Float, then by the original again. Its
context is a **hash trie** read by **projected gets**, its definitions a **loop** (a level tree of thunks passing a
value from step to step by destination), each definition's check a thunk. Its outputs (each definition's type and
errors after each repair) must equal the statics from scratch ([`tools/typecheck_ref.py`](tools/typecheck_ref.py)).

**`listtree-list`, `listtree-tree`** test the list-tree incremental isomorphism, the merge sort's treeFromList
preparation step. A list of named cells becomes a chunked level tree by a DCG; `reduceUp` turns the tree into a chunk
stream, and the stream becomes the output level tree. Then 24 edits, made to the list or to the tree, each repaired.
The demand is the output tree. Timed spans mark `inputTree` and `outputTree`, then `edit` and `repair` for each edit.

**`mergesort-tree`, `mergesort-list`** sort the same tree with a merge
where that one appends. Each leaf's chunk is sorted (`chunkSort(head)`), each node's two sorted sides are merged
lazily (within `cmerge(symbol)`), and the sorted stream becomes the output level tree. The same 24 edits and spans;
the outputs must equal a sort of the list as edited so far.

The [original scope sketch](tools/tc789/candidate.md) explains why the scope experiment checks binding identity.

## Drivers and checks

Start with a port’s example guide. Each one runs the same three edits to a small program and links the driver to its implementation. The first two definitions initially have type Int. After the second edit, the first becomes a Float and its client reports one error. The final edit clears it.

| Core | Secondary |
|---|---|
| [OCaml](https://github.com/Adapton/adapton-ml/blob/main/EXAMPLES.md) | [Fumola](https://github.com/Adapton/fumola/blob/main/EXAMPLES.md) · [Racket](https://github.com/Adapton/adapton-rkt/blob/main/EXAMPLES.md) · [Motoko](https://github.com/Adapton/adapton-mo/blob/main/EXAMPLES.md) |
| [Rust](https://github.com/Adapton/adapton-rs/blob/main/EXAMPLES.md) | [Python](https://github.com/Adapton/adapton-py/blob/main/EXAMPLES.md) · [TypeScript](https://github.com/Adapton/adapton-ts/blob/main/EXAMPLES.md) · [Haskell](https://github.com/Adapton/adapton-hs/blob/main/EXAMPLES.md) |
| [Lean](https://github.com/Adapton/adapton-lean/blob/main/EXAMPLES.md) | [Julia](https://github.com/Adapton/adapton-jl/blob/main/EXAMPLES.md) · [Elixir](https://github.com/Adapton/adapton-ex/blob/main/EXAMPLES.md) · [Scala](https://github.com/Adapton/adapton-scala/blob/main/EXAMPLES.md) · [Swift](https://github.com/Adapton/adapton-swift/blob/main/EXAMPLES.md) |

The ports own their programs and language-specific drivers. This repository defines the inputs, independent answers, histories and comparisons. Central CI runs the pinned Core ports and reports Fumola separately. Each other port selects its adopted standard with `consensus-ref`. See [membership](members.json) for coverage.

[`tools/compare.py`](tools/compare.py) compares the histories and checks the outputs;
[`tools/bench_typecheck.py`](tools/bench_typecheck.py) times `typecheck`'s repairs against checking from scratch (not part
of the consensus).

**Timing.** adapton-rs and adapton-ml are the performance-oriented implementations: [`tools/bench.py`](tools/bench.py)
times both experiments in each, in performance mode (no history), at larger sizes (merge sort: 1,000 to 100,000 elements
at K = 3 and 6; type checking: 100 to 5,000 definitions, small and large), the same inputs, edits and seeds in both, and
reports ms (first run, median repair, from scratch) and MB (peak resident set). The
[`bench`](.github/workflows/bench.yml) workflow runs it on one runner, several rounds alternating Rust and OCaml. Fumola
(the language with nice syntax, for design explorations) and adapton-lean (the formalization) agree on the histories
but are not timed.

## How consensus is kept

Each port’s `consensus-ref` selects the checkout it tests. To change an expected history,
open a proposal here and have the Core ports check against it. Once they agree, record the
adoption in [HISTORY.md](HISTORY.md) and update [members.json](members.json). Secondary
ports can keep testing their previous reference until they reproduce the change.

[`versions.json`](versions.json) pins the implementation revisions used by [central CI](.github/workflows/consensus.yml).
The run summary and `consensus` artifact show the comparison.

## Running it here

Check out each [pinned revision](versions.json) under `impl/` using the repository name. From the consensus root, build and run the Core checks. Set up Cargo, Dune and Lake first.

```sh
cargo build --release --locked --manifest-path impl/adapton-rs/experiments/Cargo.toml
(cd impl/adapton-ml && dune build experiments/)
(cd impl/adapton-lean && lake build adapton-lean)
python3 tools/check_settled.py
python3 tools/run.py --standard --rust impl/adapton-rs/experiments/target/release/consensus \
    --ocaml impl/adapton-ml/_build/default/experiments/consensus.exe \
    --lean impl/adapton-lean/.lake/build/bin/adapton-lean --out out
```

To include Fumola, build `fumola-eval` in release mode as in [CI](.github/workflows/consensus.yml) and add `--secondary fumola --fumola impl/fumola` to the last command. For the earlier checkout layout see [the v8 release tree](https://github.com/Adapton/adapton-consensus/tree/v8/drivers).
Keep the Rust and OCaml list-tree and type-checking executables beside their respective consensus binaries.
Omit a driver flag to run a subset. See `out/report.md` for the comparison.

## License

Apache-2.0, as the implementations.
