# Moving the thirteen implementations to v6

[Proposal #25](https://github.com/Adapton/adapton-consensus/pull/25) stays open until the Core evidence is in. The starting point on main is v5 for the three Core ports and v4 for ten secondary ports. The version in a proposal describes its candidate. Record a port as upgraded on main only with a passing run at an identified revision.

## What to reproduce

1. Replay the five v4 fixtures unchanged. Save the first differing event, node, edge, span or output on failure.
2. Replay both [v5 renames](RENAME.md) at 8 and 17 definitions. Check the binder, both uses, and the type and error code. Rewrite the binder and its uses before the next demand.
3. Add the [six-slot v6 scope trace](SCOPE.md). Check all eleven demands, including the move as one patch and the same-type shadow. Compare histories within this experiment. Check the full witness against the independent backwards scan even if every implementation agrees.
4. Run the [general chunking matrix](standard/general-chunking.md). Record the driver revision, K, B, demand and first differing slot. Keep the bespoke loop as a control. Compare the same observations across configurations. Compare graph histories only between ports running the same prescribed graph algorithm and configuration.
5. For performance work record first demand including output, repair plus output, fresh cost, graph operations and retained space separately. Publish timings and crossovers in the reports. Timing is never a pass condition.

## Suggested order

| Wave | Implementations | First useful result |
| --- | --- | --- |
| Core | OCaml, Rust, Lean 4 | Port the Report 010 general checker to the small identity-sensitive case in OCaml and Rust. Implement Lean independently against the same oracle. Compare each matching configuration before proposing any new canonical history. |
| Pilot | Python, TypeScript, Haskell | Exercise a dynamic implementation, a JavaScript target and a lazy implementation. Confirm the harness catches stale targets, skipped demands and reordered writes. Publish one minimal adapter example. |
| Remaining secondary ports | Racket, Motoko, Scala, Swift, Julia, Elixir | Use the pilot format. Run the v4, v5 and v6 checks separately so the first incompatible version is evident. |
| Parallel track | Fumola | Start alongside the pilot. Reuse the pinned evaluator where possible. Add rename and scope support to its generator and compare the observations, documenting any unavailable edge statuses. |

## Review and adoption

Keep one evidence row per port with its repository commit, proposal SHA, highest complete history suite, matrix results and link to CI. An omitted configuration is pending. A successful Python model run alone gives no port credit. When a proposal changes, rerun against the new SHA. Preserve the previous fixtures byte for byte.

Follow [WORKFLOW.md](WORKFLOW.md) for coordinated Core review, consensus-ref changes, merge and tagging. Decide explicitly whether to promote matching matrix histories before tagging. A missing Core implementation blocks promotion. Secondary ports can land independently when their own evidence is ready. Registry publication is separate.
