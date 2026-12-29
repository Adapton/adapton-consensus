# Adapton standard v10

[Consensus #60](https://github.com/Adapton/adapton-consensus/pull/60) adds five [binding-view fixtures](binding-views/) to [v9](release-v9.md). All earlier checks remain in force. This is an additional experiment using existing engine operations. There are no new event kinds or semantics.

## What the editor asks for

See the [program and answer format](../experiments/binding-views/README.md#replay-in-another-language). Each trace begins with graph construction and one root force inside the initial span. Each repair span replaces one definition, puts the next revision in the affected chunk and forces the same root. Check the answers against the independent OCaml specification. Compare events including timing boundaries and counters, node versions and edges using the repository normalizer. Wall-clock measurements are outside agreement.

* Shadow exposes an older binding with the same type, then removes it.
* Branches repeats the timed program in three blocks at K = 0, 1 and 3. Edits include a Float, a Bool condition, mismatched branches and undo.
* Suffix removes a binding needed by every later reader and restores it through a Float.

The [Lean program](../experiments/binding-views/Views.lean) runs the pinned evaluator's recursive type checker. It represents the input store by selecting the chunk's syntax at its observed revision. The evaluator performs the lookups, type checks, graph edits and demands. The native ports use the same checker and graph code as their own timing runs. The oracle decides only answer correctness. Each core history must agree independently.

## Replay

Use the [pinned sources](../versions.json) and the toolchains in the [workflow](../.github/workflows/consensus.yml). Build the Lean checkout with Lake. From the consensus root, run the following in addition to the inherited manifest, grid, checkpoint and Standing checks.

    dir=experiments/binding-views
    out=$(mktemp -d)
    bash "$dir/build.sh" /path/to/adapton-ml /path/to/adapton-rs "$out"
    python3 "$dir/agreement.py" --ocaml "$out/ml" --oracle "$out/oracle" --rust "$out/target/release/views" --lean /path/to/adapton-lean

Pass a single port flag for that member's fixture check. A dash in either library position skips that build. To propose replacement fixtures, supply all three ports, the oracle and an unused directory with `--candidate`. Review the diff and follow [the workflow](../WORKFLOW.md) before adoption. Secondary members retain their recorded versions until they reproduce the additional cases.
