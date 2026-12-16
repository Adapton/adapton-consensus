# adapton-lean's driver

[Rename.lean](Rename.lean) builds the two rename cases as programs in the Core calculus.
The runner calls `lake env lean --run` from the Lean checkout containing the supplied
`.lake/build/bin/adapton-lean`. Keep Lake on PATH. The pinned evaluator supplies the history.

Each earlier experiment is a program written in adapton-lean's own core calculus, in the adapton-lean repository, so that its theorems can be stated about the very program the consensus runs:

- the merge sort: [`AdaptonLean/Experiments/MergeSort.lean`](https://github.com/Adapton/adapton-lean/blob/main/AdaptonLean/MergeSort.lean)
- the type checker: [`AdaptonLean/Experiments/Typecheck.lean`](https://github.com/Adapton/adapton-lean/blob/main/AdaptonLean/Typecheck.lean), on top of `Lib/HashTrie.lean` and `Lib/Loop.lean`

Its executable runs them. [`tools/run.py`](../../tools/run.py) calls it with the same arguments it gives the OCaml driver:

```
adapton-lean mergesort NAME N K STICKY_ABOVE SEED p,q,... history.json
adapton-lean typecheck history NAME SHAPE N K EDITS history.json
```

The executable prints the outputs (`OUT [...]`) and writes the history, read off the run's derivation tree, in the same JSON as the others. CI builds it from the commit [`versions.json`](../../versions.json) pins (`.lake/build/bin/adapton-lean`).
