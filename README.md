# adapton-consensus

**Do the implementations of Adapton agree?** This repository holds the experiments, run in each, and the comparison of
what each logged. Its members are in two groups ([`members.json`](members.json), [WORKFLOW](WORKFLOW.md)).

**Core**: a new version of the standard needs all three.
- [adapton-ml](https://github.com/Adapton/adapton-ml), Adapton as an OCaml library;
- [adapton-rs](https://github.com/Adapton/adapton-rs), Adapton as a Rust library;
- [adapton-lean](https://github.com/Adapton/adapton-lean), a formalization rather than an implementation: Adapton's
  graphical semantics in Lean 4, with a core calculus whose evaluator can be run to give concrete histories and reasoned
  about in Lean.

**Secondary**: each follows when it can, and says which version it reproduces.
- [Fumola](https://github.com/Adapton/fumola), a language whose execution model is Adapton's, in Rust: version 3;
- [adapton-hs](https://github.com/Adapton/adapton-hs), in Haskell: joining;
- [adapton-rkt](https://github.com/Adapton/adapton-rkt), in Racket: work in progress;
- [adapton-mo](https://github.com/Adapton/adapton-mo), in Motoko: work in progress.

Each keeps a **history** in its history mode: every event, every node version and every edge, in the order they
happened, with Fumola's identities (node ids `(space, time, meta-time)`, edge ids from 1001, and a meta-time that ticks
at each put, poke, get, force, end of an evaluation and re-evaluation). Each writes it in the JSON of Fumola's
`IntoJSON` (`{ "events": [...], "nodes": [...], "edges": [...] }`). **Agreement** means the same items, in the same
order, with the same identities and shapes. Only how a language shows a value or a thunk's body is set aside: each
has its own notion of functions and values.

## The experiments

The standard is **version 4** ([`standard/`](standard), [HISTORY](HISTORY.md) entry 13): six experiments, named in
[`experiments.json`](experiments.json), each run by every member in the same steps, in the same order, and agreed on
item for item: the history, where each timed span begins and ends, and the engine's counts within each span.

**`mergesort`**: report 92's lazy incremental merge sort (balanced chunked, the whole output demanded), 300 elements,
chunk level K = 3, sticky level K + 3, then 20 removals at random positions, each kept and repaired. Its outputs (the
sorted output after each force) must equal a sort from scratch of the input as edited so far.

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
the outputs must equal a sort of the list as edited so far. The older `mergesort` experiment, whose edits walk the
list, is kept.

| | Fumola | adapton-rs | adapton-ml | adapton-lean |
|---|---|---|---|---|
| merge sort driver | [`drivers/fumola/gen.py`](drivers/fumola/gen.py) writes the program; `fumola-eval` runs it | [`drivers/rust`](drivers/rust/src/main.rs) | [`drivers/ocaml/consensus.ml`](drivers/ocaml/consensus.ml) | its executable, `adapton-lean mergesort ...` (no driver code: [`drivers/lean`](drivers/lean/README.md) says why) |
| the sort | `fumola/collections/levelTree.fumola` | `src/level_tree.rs` | `src/level_tree.ml` | `AdaptonLean/Experiments/MergeSort.lean`, in its core calculus |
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

[`versions.json`](versions.json) pins each implementation to a commit. **Each version of this repository bumps one or
more of them**; [CI](.github/workflows/consensus.yml) builds the four at their pins, runs the experiments, compares,
and reports in the run's summary (and the `consensus` artifact, with the four histories and their outputs).
[`HISTORY.md`](HISTORY.md) records each time the experiments are redone, and what happened.

## How consensus is kept

[`WORKFLOW.md`](WORKFLOW.md): no implementation is canonical; the agreed history is the standard. A change that makes
one implementation drift is caught by its own CI and made to agree again; a new semantics is proposed here, by any of the four,
and adopted only when all four reproduce it. It also says which of these pieces are in place and which are still to
build.

## Running it here

```
python3 tools/run.py --fumola ../fumola --rust drivers/rust/target/release/consensus \
    --ocaml drivers/ocaml/_build/default/consensus.exe --out out
```

with `../fumola` a Fumola checkout with `target/release/fumola-eval` built, `drivers/rust` built with adapton-rs at
`impl/adapton-rs`, and `drivers/ocaml` built with adapton-ml at `drivers/ocaml/vendor/adapton-ml`. Any of them may
be left out.

## License

Apache-2.0, as the implementations.
