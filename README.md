# adapton-consensus

**Do the implementations of Adapton agree?** This repository holds the experiments, run in each, and the comparison of
what each logged. Its members are in two groups ([`members.json`](members.json), [WORKFLOW](WORKFLOW.md)).

The three Core members reproduce **v6**. The ten secondary members remain at v4. Adoption requires agreement from the three core members.
Secondary members can follow on their own schedule and record the version they reproduce.

| Member | Language | Group | Standard |
|---|---|---|---|
| [adapton-ml](https://github.com/Adapton/adapton-ml) | OCaml | Core | v6 |
| [adapton-rs](https://github.com/Adapton/adapton-rs) | Rust | Core | v6 |
| [adapton-lean](https://github.com/Adapton/adapton-lean) | Lean 4 | Core | v6 |
| [Fumola](https://github.com/Adapton/fumola) | Fumola (interpreter in Rust) | Secondary | v4 |
| [adapton-hs](https://github.com/Adapton/adapton-hs) | Haskell | Secondary | v4 |
| [adapton-rkt](https://github.com/Adapton/adapton-rkt) | Racket | Secondary | v4 |
| [adapton-mo](https://github.com/Adapton/adapton-mo) | Motoko | Secondary | v4 |
| [adapton-ts](https://github.com/Adapton/adapton-ts) | TypeScript | Secondary | v4 |
| [adapton-py](https://github.com/Adapton/adapton-py) | Python | Secondary | v4 |
| [adapton-scala](https://github.com/Adapton/adapton-scala) | Scala | Secondary | v4 |
| [adapton-swift](https://github.com/Adapton/adapton-swift) | Swift | Secondary | v4 |
| [adapton-jl](https://github.com/Adapton/adapton-jl) | Julia | Secondary | v4 |
| [adapton-ex](https://github.com/Adapton/adapton-ex) | Elixir | Secondary | v4 |

Lean 4 formalizes Adapton’s graphical semantics. Its executable evaluator produces histories for programs in
its core calculus. Fumola is a language whose execution model is Adapton.

Each keeps a **history** in its history mode: every event, every node version and every edge, in the order they
happened, with Fumola's identities (node ids `(space, time, meta-time)`, edge ids from 1001, and a meta-time that ticks
at each put, poke, get, force, end of an evaluation and re-evaluation). Each writes it in the JSON of Fumola's
`IntoJSON` (`{ "events": [...], "nodes": [...], "edges": [...] }`). **Agreement** means the same items, in the same
order, with the same identities and shapes. The checker ignores the printed representations of values, bodies and projections, as well as edge status.
It checks experiment outputs separately against from-scratch results.

## Adapton implementation notes

**[Adapton implementation notes](https://adapton.github.io/adapton-consensus/reports/)** is a numbered series of
reports on implementing Adapton: what the members measure, where their time goes, and what the next
implementation should check. The series page lists every report, newest first.

[Report 009 · Which parts of a Hazel edit can the browser reuse?](https://adapton.github.io/adapton-consensus/reports/009/) replays project revisions and keyboard events in Chromium.

[Report 008 · One analysis, 1,024 summaries](https://adapton.github.io/adapton-consensus/reports/008/) compares root diagnostics, one suffix and complete editor summaries.

[Report 007 · What happens when the next gap is full?](https://adapton.github.io/adapton-consensus/reports/007/) tests five block capacities against sparse traversal and warm DefStatics. [Measurements and reproduction for all three reports](tools/tc789/).

[Report 006 · Keeping the traversal tree across scope changes](https://adapton.github.io/adapton-consensus/reports/006/) compares sparse traversal with rebuilding and warm DefStatics. [Measurements and reproduction](tools/tc6/).

[Report 005 · When a use changes its binding](https://adapton.github.io/adapton-consensus/reports/005/) compares per-name operation histories and DefStatics for scope changes. [Measurements and reproduction](tools/tc5/).

[Report 004 · How much of a type checker should change after a rename?](https://adapton.github.io/adapton-consensus/reports/004/) compares incremental scope indexes in Hazel. [Measurements and reproduction](tools/tc4/).

[Report 003 · What does a type checker need to remember?](https://adapton.github.io/adapton-consensus/reports/003/) measures 90-edit sessions in OCaml and Rust. [Reproduce the Core study](tools/tc3/).

[Report 002 · When does incremental type checking pay?](https://adapton.github.io/adapton-consensus/reports/002/) compares the standard’s toy checker across nine ports. The [benchmark and raw measurements](tools/tc2/) separate single-edit savings from repayment of the initial graph.

Each report is one standalone page, `reports/NNN/index.html`, listed in [reports/series.json](reports/series.json);
[tools/make_report_site.py](tools/make_report_site.py) says how to add one. The reports' timing experiments are
separate from the consensus checks.

## Illustrating a DCG

The standard includes an [optional visual language for agents and implementors](standard/README.md#drawing-a-demanded-computation-graph). It covers node shapes, action arrows, signaling and repair. Illustrations have no effect on conformance.

## The experiments

The standard is **version 6** ([`standard/`](standard), [HISTORY](HISTORY.md) entry 18): eight experiments, named in
[`experiments.json`](experiments.json), each run by every Core member in the same steps, in the same order, and agreed on
item for item: the history, where each timed span begins and ends, and the engine's counts within each span.

**`typecheck-scope`** checks [binding identity across scope changes](SCOPE.md).
Insert a same-type shadow, move it, retype it, then delete and restore bindings.
The oracle checks each use even when the type stays the same.

**`typecheck-rename-8` and `typecheck-rename-17`** run [seeded refactorings](RENAME.md) with stable slots.
Each edit replaces a binder and all its uses before one demand. The oracle checks the rewritten program and its statics.
[Report 002](https://adapton.github.io/adapton-consensus/reports/002/#rename) gives the larger performance runs.

**`typecheck`**: a toy version of Hazel report 98's type-checking experiment. A program of top-level definitions (in a
small language of integers, floats, variables, arithmetic, a comparison and `if`) has its statics kept up to date as
one definition at a time is edited: replaced by a term of the same type, by a Float, then by the original again. Its
context is a **hash trie** read by **projected gets**, its definitions a **loop** (a level tree of thunks passing a
value from step to step by destination), each definition's check a thunk. Its outputs (each definition's type and
errors after each repair) must equal the statics from scratch ([`tools/typecheck_ref.py`](tools/typecheck_ref.py)).

**`listtree-list`, `listtree-tree`** (version 3): the list-tree incremental isomorphism, the merge sort's treeFromList
preparation step. A list of named cells becomes a chunked level tree by a DCG; `reduceUp` turns the tree into a chunk
stream, and the stream becomes the output level tree. Then 24 edits, made to the list or to the tree, each repaired.
The demand is the output tree. Timed spans mark `inputTree` and `outputTree`, then `edit` and `repair` for each edit.

**`mergesort-tree`, `mergesort-list`** (version 4): the merge sort on the list tree: the same program with a merge
where that one appends. Each leaf's chunk is sorted (`chunkSort(head)`), each node's two sorted sides are merged
lazily (within `cmerge(symbol)`), and the sorted stream becomes the output level tree. The same 24 edits and spans;
the outputs must equal a sort of the list as edited so far. These replace the `mergesort` experiment of versions 1
to 3 (report 92's sort, 300 elements, 20 removals), whose edits walked the list and whose cuts re-read it: it is no
longer in the standard.

The [scope-change experiment sketch](tools/tc789/candidate.md) is a proposal only. Its from-scratch observations exercise same-type shadowing and moves. V5 remains unchanged.

## Drivers and checks

Central CI runs the three core members and reports Fumola separately. The other nine members run
the shared checker in their own repositories. See the adapters for
[Haskell](https://github.com/Adapton/adapton-hs/blob/main/test/check.py),
[Racket](https://github.com/Adapton/adapton-rkt/blob/main/tests/check.py),
[Motoko](https://github.com/Adapton/adapton-mo/blob/main/tests/check.py),
[TypeScript](https://github.com/Adapton/adapton-ts/blob/main/tests/check.py),
[Python](https://github.com/Adapton/adapton-py/blob/main/tests/check.py),
[Scala](https://github.com/Adapton/adapton-scala/blob/main/tests/check.py),
[Swift](https://github.com/Adapton/adapton-swift/blob/main/tests/check.py),
[Julia](https://github.com/Adapton/adapton-jl/blob/main/test/check.py) and
[Elixir](https://github.com/Adapton/adapton-ex/blob/main/test/check.py).

| | Fumola | adapton-rs | adapton-ml | adapton-lean |
|---|---|---|---|---|
| list-tree and merge sort drivers | [generator](drivers/fumola/gen.py) and `fumola-eval` | [listtree.rs](drivers/rust/src/bin/listtree.rs) | [listtree.ml](drivers/ocaml/listtree.ml) | [Lean executable](drivers/lean/README.md) with the `listtree` command |
| typecheck driver | `gen.py` writes it (`fumola/examples/typecheck/typecheck.fumola`) | [`drivers/rust/src/bin/typecheck.rs`](drivers/rust/src/bin/typecheck.rs) | [`drivers/ocaml/typecheck.ml`](drivers/ocaml/typecheck.ml) | its executable: `adapton-lean typecheck history ...` |
| projected gets | `getAt` (`adapton.fumola`) | `src/proj.rs`, `get_at` | `src/proj.ml`, `get_at` | in the calculus and its derivation rules |
| the hash trie | `fumola/collections/hashTrie.fumola` | `src/hash_trie.rs` | `src/hash_trie.ml` | `AdaptonLean/Lib/HashTrie.lean` |
| the loop | `fumola/collections/loop.fumola` | `src/loops.rs` | `src/loop.ml` | `AdaptonLean/Lib/Loop.lean` |
| the history as JSON | `adapton.fumola`'s `IntoJSON` | `history::into_json` | `History.to_json` | `History.json`, read off the run's derivation |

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

## Versions

[`members.json`](members.json) records membership and the standard each member reproduces.
[`versions.json`](versions.json) pins the four repositories built by [central CI](.github/workflows/consensus.yml).
The run summary and `consensus` artifact report the comparison.
[`HISTORY.md`](HISTORY.md) records changes to the standard.

## How consensus is kept

Any member may propose a change. The agreed history is the standard. A proposal can be adopted when
OCaml, Rust and Lean 4 all reproduce it. A secondary member can keep checking against an earlier tag
until it catches up. See [WORKFLOW.md](WORKFLOW.md) for the adoption and joining procedures.

## Running it here

```
python3 tools/run.py --standard --secondary fumola --fumola ../fumola --rust drivers/rust/target/release/consensus \
    --ocaml drivers/ocaml/_build/default/consensus.exe \
    --lean impl/adapton-lean/.lake/build/bin/adapton-lean --out out
```

Build the executables first. The [CI workflow](.github/workflows/consensus.yml) shows the checkout paths and
build commands for all four. The example uses a sibling Fumola checkout and a local Lean build.
Keep the Rust and OCaml list-tree and type-checking executables beside their respective consensus binaries.
Omit a driver flag to run a subset. See `out/report.md` for the comparison.

## License

Apache-2.0, as the implementations.
