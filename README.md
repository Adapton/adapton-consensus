# adapton-consensus

**Do the implementations of Adapton agree?** This repository holds the experiments, run in each, and the comparison of
what each logged:

- [Fumola](https://github.com/Adapton/fumola), a language whose execution model is Adapton's, in Rust;
- [adapton-rs](https://github.com/Adapton/adapton-rs), Adapton as a Rust library;
- [adapton-ml](https://github.com/Adapton/adapton-ml), Adapton as an OCaml library;
- [adapton-lean](https://github.com/Adapton/adapton-lean), a formalization rather than an implementation: Adapton's
  graphical semantics in Lean 4, with a core calculus whose evaluator can be run to give concrete histories and reasoned
  about in Lean. It joined in [HISTORY](HISTORY.md) entry 5, as an equal member.

Each keeps a **history** in its history mode: every event, every node version and every edge, in the order they
happened, with Fumola's identities (node ids `(space, time, meta-time)`, edge ids from 1001, and a meta-time that ticks
at each put, poke, get, force, end of an evaluation and re-evaluation). Each writes it in the JSON of Fumola's
`IntoJSON` (`{ "events": [...], "nodes": [...], "edges": [...] }`). **Agreement** means the same items, in the same
order, with the same identities and shapes. Only how a language shows a value or a thunk's body is set aside: each
has its own notion of functions and values.

## The experiment

[`experiments.json`](experiments.json) names it: report 92's lazy incremental merge sort (balanced chunked, the whole
output demanded), 300 elements, chunk level K = 3, sticky level K + 3, then 20 removals at random positions, each kept
and repaired. Each implementation runs the same steps in the same order:

| | Fumola | adapton-rs | adapton-ml | adapton-lean |
|---|---|---|---|---|
| driver | [`drivers/fumola/gen.py`](drivers/fumola/gen.py) writes the program; `fumola-eval` runs it | [`drivers/rust`](drivers/rust/src/main.rs) | [`drivers/ocaml`](drivers/ocaml/consensus.ml) | its own executable: `adapton-lean mergesort ...` |
| the sort | `fumola/collections/levelTree.fumola` | `src/level_tree.rs` | `src/level_tree.ml` | `AdaptonLean/MergeSort.lean`, in its core calculus |
| the history as JSON | `adapton.fumola`'s `IntoJSON` | `history::into_json` | `History.to_json` | `History.json`, read off the run's derivation |

Each run's outputs (the sorted output after each force) are checked too: equal across all of them, and equal to a sort
from scratch of the input as edited so far ([`tools/compare.py`](tools/compare.py) makes the input again).

## The second experiment, proposed: type checking

`typecheck` (in [`experiments.json`](experiments.json), proposed in [HISTORY](HISTORY.md) entry 6) is a toy version of
Hazel report 98's: a program of top-level definitions has its statics kept up to date as one definition at a time is
edited. Its context is a **hash trie** and its definitions a **loop** (a level tree of thunks passing a value from step to
step by destination), two structures each library is to provide beside the level tree; its reads of the trie are
**projected** gets. The language, its rules and the programs are in [`drivers/ocaml/typecheck.ml`](drivers/ocaml/typecheck.ml);
[`tools/typecheck_ref.py`](tools/typecheck_ref.py) computes the right outputs from scratch. all four run it and agree (4 of 4: Adapton/adapton-ml#3, Adapton/adapton-rs#4, Adapton/fumola#164, Adapton/adapton-lean#1);
the others are to follow. [`tools/bench_typecheck.py`](tools/bench_typecheck.py) times the repairs against checking from
scratch (not part of the consensus).

## Versions

[`versions.json`](versions.json) pins each implementation to a commit. **Each version of this repository bumps one or
more of them**; [CI](.github/workflows/consensus.yml) builds the four at their pins, runs the experiment, compares,
and reports in the run's summary (and the `consensus` artifact, with the four histories and their outputs).
[`HISTORY.md`](HISTORY.md) records each time the experiment is redone, and what happened.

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
